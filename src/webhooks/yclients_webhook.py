# src/webhooks/yclients_webhook.py
import logging
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Optional

from fastapi import APIRouter, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from src.database.models import User, Booking
from src.database.db import AsyncSessionFactory
from src.config.config import settings
from src.services.yclients import get_or_create_user_token  # реализуем ниже

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/webhook/yclients", status_code=status.HTTP_200_OK)
async def yclients_webhook(request: Request):
    """
    Обрабатывает вебхуки от YClients: record_created, record_changed, record_deleted.
    """
    payload = await request.json()
    logger.debug(f"Получен вебхук от YClients: {payload}")

    event_type = payload.get("event")
    if event_type not in ("record_created", "record_changed", "record_deleted"):
        logger.warning(f"Неизвестный тип события: {event_type}")
        return {"status": "ignored"}

    company_id = payload.get("company_id")
    if company_id != settings.YCLIENTS_COMPANY_ID:
        logger.warning(f"Неверный company_id: {company_id}")
        return {"status": "ignored"}

    user_token = payload.get("user_token")
    if not user_token:
        logger.error("Отсутствует user_token в вебхуке")
        return {"status": "error", "message": "user_token required"}

    record_data = payload.get("data", {})
    record_id = str(record_data.get("record_id"))
    if not record_id:
        logger.error("Отсутствует record_id")
        return {"status": "error", "message": "record_id required"}

    async with AsyncSessionFactory() as session:
        try:
            await _process_booking_event(
                session=session,
                event_type=event_type,
                record_id=record_id,
                record_data=record_data,
                user_token=user_token,
            )
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.exception(f"Ошибка при обработке вебхука: {e}")
            return {"status": "error", "message": str(e)}

    return {"status": "ok"}


# src/webhooks/yclients_webhook.py (продолжение)

async def _process_booking_event(
    session: AsyncSession,
    event_type: str,
    record_id: str,
    record_data: dict,
    user_token: str,
) -> None:
    """Обрабатывает событие и сохраняет запись в БД."""
    from yclients import YClientsAPI  # импорт внутри функции для избежания блокировки
    import asyncio

    # Получаем данные записи через YClients API
    def fetch_booking_sync():
        api = YClientsAPI(
            token=settings.YCLIENTS_PARTNER_TOKEN,
            company_id=settings.YCLIENTS_COMPANY_ID,
            form_id=987654321,  # ← ваш реальный form_id
        )
        api.update_user_token(user_token)
        return api.get_record(record_id)

    # Выполняем синхронный вызов в отдельном потоке
    loop = asyncio.get_event_loop()
    booking_response = await loop.run_in_executor(None, fetch_booking_sync)

    if not booking_response.get("success"):
        raise ValueError(f"Ошибка получения записи {record_id}: {booking_response}")

    booking = booking_response["data"]

    # Извлекаем данные
    client_info = booking.get("client", {})
    phone = _normalize_phone(client_info.get("phone"))
    raw_datetime = booking.get("datetime")  # timestamp или ISO?

    if not raw_datetime:
        raise ValueError("Отсутствует datetime в записи")

    # Преобразуем дату
    if isinstance(raw_datetime, int):
        visit_dt = datetime.fromtimestamp(raw_datetime, tz=ZoneInfo("UTC"))
    else:
        visit_dt = datetime.fromisoformat(raw_datetime.replace("Z", "+00:00"))

    visit_dt = visit_dt.astimezone(settings.TIMEZONE).replace(tzinfo=None)  # naive в локальном TZ

    # Находим или создаём пользователя
    user: Optional[User] = None
    if phone:
        result = await session.execute(select(User).where(User.phone == phone))
        user = result.scalar_one_or_none()

    if not user:
        logger.info(f"Пользователь с телефоном {phone} не найден в Telegram")
        # Можно создать "тень" пользователя без chat_id, если нужно
        return

    # Находим существующую запись
    result = await session.execute(
        select(Booking).where(Booking.yclients_booking_id == record_id)
    )
    existing_booking: Optional[Booking] = result.scalar_one_or_none()

    if event_type == "record_deleted":
        if existing_booking:
            existing_booking.status = "cancelled"
        return

    # Создаём или обновляем запись
    staff_name = booking.get("staff", {}).get("name", "Неизвестен")
    service_titles = [s.get("title", "Услуга") for s in booking.get("services", [])]
    service_name = ", ".join(service_titles)
    comment = booking.get("comment", "")

    if existing_booking:
        existing_booking.staff_name = staff_name
        existing_booking.service_name = service_name
        existing_booking.visit_datetime = visit_dt
        existing_booking.status = "active"
        existing_booking.comment = comment
        existing_booking.reminder_sent = False  # сбросить напоминание при изменении
    else:
        new_booking = Booking(
            yclients_booking_id=record_id,
            user_id=user.id,
            staff_name=staff_name,
            service_name=service_name,
            visit_datetime=visit_dt,
            status="active",
            comment=comment,
            reminder_sent=False,
        )
        session.add(new_booking)
        