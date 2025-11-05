from datetime import datetime, timedelta
from typing import Optional, List

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Booking, User


class BookingRepository:
    """
    Репозиторий для работы с записями (bookings)
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_yclients_id(self, yclients_booking_id: str) -> Optional[Booking]:
        """Получить запись по ID из YClients."""
        result = await self.session.execute(
            select(Booking).where(Booking.yclients_booking_id == yclients_booking_id)
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        yclients_booking_id: str,
        user_id: int,
        staff_name: str,
        service_name: str,
        visit_datetime: datetime,
        comment: Optional[str] = None,
    ) -> Booking:
        """Создать новую запись."""
        booking = Booking(
            yclients_booking_id=yclients_booking_id,
            user_id=user_id,
            staff_name=staff_name,
            service_name=service_name,
            visit_datetime=visit_datetime,
            comment=comment,
            status="active",
            reminder_sent=False,
        )
        self.session.add(booking)
        await self.session.flush()
        return booking

    async def update(
        self,
        booking: Booking,
        staff_name: str,
        service_name: str,
        visit_datetime: datetime,
        comment: Optional[str] = None,
    ) -> None:
        """Обновить существующую запись."""
        booking.staff_name = staff_name
        booking.service_name = service_name
        booking.visit_datetime = visit_datetime
        booking.comment = comment
        booking.status = "active"
        booking.reminder_sent = False  # Сбросить напоминание при изменении

    async def mark_as_cancelled(self, yclients_booking_id: str) -> bool:
        """Отметить запись как отменённую."""
        booking = await self.get_by_yclients_id(yclients_booking_id)
        if booking and booking.status != "cancelled":
            booking.status = "cancelled"
            return True
        return False

    async def get_pending_reminders(self, now: datetime, window_minutes: int = 5) -> List[Booking]:
        """
        Получить записи, для которых нужно отправить напоминание.
        Ищет записи, у которых visit_datetime в интервале [now + 2h - window, now + 2h + window]
        и reminder_sent == False.
        """
        target_time = now + timedelta(hours=2)
        start = target_time - timedelta(minutes=window_minutes)
        end = target_time + timedelta(minutes=window_minutes)

        result = await self.session.execute(
            select(Booking)
            .where(
                and_(
                    Booking.visit_datetime >= start,
                    Booking.visit_datetime <= end,
                    Booking.reminder_sent.is_(False),
                    Booking.status == "active",
                )
            )
            .join(Booking.user)
            .where(User.telegram_chat_id.isnot(None))
        )
        return list(result.scalars().all())

    async def mark_reminder_sent(self, booking_id: int) -> None:
        """Отметить, что напоминание отправлено."""
        booking = await self.session.get(Booking, booking_id)
        if booking:
            booking.reminder_sent = True