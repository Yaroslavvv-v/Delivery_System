from sqlalchemy import Integer, String, Float
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class Tariff(Base):
    __tablename__ = "tariffs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    base_price: Mapped[float] = mapped_column(Float, nullable=False)
    price_per_km: Mapped[float] = mapped_column(Float, nullable=False)

    def __init__(self, name, base_price, price_per_km):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Некорректное название тарифа")

        if (
            isinstance(base_price, bool)
            or not isinstance(base_price, (int, float))
            or base_price < 0
        ):
            raise ValueError("Некорректная базовая стоимость")

        if (
            isinstance(price_per_km, bool)
            or not isinstance(price_per_km, (int, float))
            or price_per_km < 0
        ):
            raise ValueError("Некорректная цена за километр")

        self.name = name.strip()
        self.base_price = float(base_price)
        self.price_per_km = float(price_per_km)

    def calculate_price(self, distance):
        if (
            isinstance(distance, bool)
            or not isinstance(distance, (int, float))
            or distance < 0
        ):
            raise ValueError("Некорректное расстояние")

        return round(self.base_price + self.price_per_km * distance, 2)

    def update_price(self, base_price, price_per_km):
        if any(
            isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0
            for v in (base_price, price_per_km)
        ):
            raise ValueError("Некорректная стоимость")

        self.base_price = float(base_price)
        self.price_per_km = float(price_per_km)
