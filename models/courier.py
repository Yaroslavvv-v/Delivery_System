from sqlalchemy import String, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base


class Courier(Base):
    __tablename__ = "couriers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(11), unique=True, nullable=False)
    transport: Mapped[str] = mapped_column(String(50), nullable=False)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True)
    orders: Mapped[list["Order"]] = relationship(back_populates="courier")

    def __init__(self, name, phone, transport):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Некорректное имя")

        if not isinstance(phone, str) or not phone.strip():
            raise ValueError("Некорректный телефон")

        if not isinstance(transport, str) or not transport.strip():
            raise ValueError("Некорректный транспорт")

        self.name = name.strip()
        self.phone = phone.strip()
        self.transport = transport.strip()
        self.is_available = True

    def change_availability(self, status):
        if not isinstance(status, bool):
            raise ValueError("Статус должен быть True или False")

        self.is_available = status

    def change_transport(self, transport):
        if not isinstance(transport, str) or not transport.strip():
            raise ValueError("Некорректный транспорт")

        self.transport = transport.strip()

    def get_info(self):
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "transport": self.transport,
            "is_available": self.is_available,
        }
