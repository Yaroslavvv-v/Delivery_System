from datetime import date
from math import isfinite
from sqlalchemy import Integer, String, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.base import Base


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_on: Mapped[date | None] = mapped_column(default=date.today)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), nullable=False)
    courier_id: Mapped[int | None] = mapped_column(
        ForeignKey("couriers.id"), nullable=True
    )
    address: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(String(300), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="Новый")
    client: Mapped["Client"] = relationship(back_populates="orders")
    courier: Mapped["Courier | None"] = relationship(back_populates="orders")

    statuses = ["Новый", "Назначен", "В пути", "Доставлен", "Отменён"]

    def __init__(self, client_id, address, description, price):
        if not isinstance(client_id, int) or client_id <= 0:
            raise ValueError("Некорректный ID клиента")
        if not isinstance(address, str) or not address.strip():
            raise ValueError("Некорректный адрес")
        if not isinstance(description, str) or not description.strip():
            raise ValueError("Некорректное описание")
        if (
            not isinstance(price, (int, float))
            or isinstance(price, bool)
            or not isfinite(price)
            or price <= 0
        ):
            raise ValueError("Некорректная стоимость")

        self.client_id = client_id
        self.courier_id = None
        self.address = address.strip()
        self.description = description.strip()
        self.price = price
        self.status = "Новый"

    def assign_courier(self, courier):
        if self.status != "Новый":
            raise ValueError("Нельзя назначить курьера")
        if not courier.is_available:
            raise ValueError("Курьер занят")

        self.courier_id = courier.id
        courier.change_availability(False)
        self.status = "Назначен"

    def change_status(self, new_status):
        allowed = {
            "Новый": ["Отменён"],
            "Назначен": ["В пути", "Отменён"],
            "В пути": ["Доставлен"],
            "Доставлен": [],
            "Отменён": [],
        }

        if new_status not in allowed.get(self.status, []):
            raise ValueError("Недопустимое изменение статуса")

        self.status = new_status

    def get_info(self):
        return {
            "id": self.id,
            "client_id": self.client_id,
            "courier_id": self.courier_id,
            "address": self.address,
            "description": self.description,
            "price": self.price,
            "status": self.status,
        }
