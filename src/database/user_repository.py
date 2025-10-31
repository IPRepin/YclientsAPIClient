from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import User


class UserRepository:
    """
    Репозиторий для работы с пользователями
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_phone(self, phone: str) -> Optional[User]:
        """Получить пользователя по нормализованному телефону."""
        result = await self.session.execute(
            select(User).where(User.phone == phone)
        )
        return result.scalar_one_or_none()

    async def get_by_telegram_chat_id(self, chat_id: int) -> Optional[User]:
        """Получить пользователя по telegram_chat_id."""
        result = await self.session.execute(
            select(User).where(User.telegram_chat_id == chat_id)
        )
        return result.scalar_one_or_none()

    async def create(self, phone: str, fullname: Optional[str] = None) -> User:
        """Создать нового пользователя."""
        user = User(phone=phone, fullname=fullname)
        self.session.add(user)
        await self.session.flush()  # Получаем ID без коммита
        return user

    async def update_telegram_chat_id(self, user_id: int, chat_id: int) -> bool:
        """Привязать Telegram-аккаунт к пользователю."""
        user = await self.session.get(User, user_id)
        if user and user.telegram_chat_id is None:
            user.telegram_chat_id = chat_id
            return True
        return False