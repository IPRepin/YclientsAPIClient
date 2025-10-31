from sqlalchemy import Integer, String, Boolean, DateTime, ForeignKey, VARCHAR
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime

from src.database.connect_db import BaseModel


class User(BaseModel):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, index=True)
    phone: Mapped[str] = mapped_column(VARCHAR(50), nullable=False, unique=True, index=True)
    fullname: Mapped[str] = mapped_column(VARCHAR(255), nullable=True)
    telegram_chat_id: Mapped[int] = mapped_column(Integer, unique=True, nullable=True)

    bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, phone={self.phone}, chat_id={self.telegram_chat_id})>"


class Booking(BaseModel):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, index=True)
    yclients_booking_id: Mapped[str] = mapped_column(VARCHAR(50), unique=True, index=True, nullable=False)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="bookings")

    staff_name: Mapped[str] = mapped_column(String, nullable=False)
    service_name: Mapped[str] = mapped_column(String, nullable=False)
    visit_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)  # naive local time
    comment: Mapped[str] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default="active")

    reminder_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False),
                                                 default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Booking(id={self.id}, yclients_id={self.yclients_booking_id}, datetime={self.visit_datetime})>"
