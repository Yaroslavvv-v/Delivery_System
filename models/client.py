from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(11), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    orders: Mapped[list["Order"]] = relationship(back_populates="client")

    def __init__(self, name, phone, email):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Некорректное имя")

        if not isinstance(phone, str) or not phone.strip():
            raise ValueError("Некорректный телефон")

        if not isinstance(email, str) or "@" not in email:
            raise ValueError("Некорректная почта")

        self.name = name.strip()
        self.phone = phone.strip()
        self.email = email.strip()

    def update_name(self, name):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Некорректное имя")

        self.name = name.strip()

    def update_phone(self, phone):
        if not isinstance(phone, str) or not phone.strip():
            raise ValueError("Некорректный телефон")

        self.phone = phone.strip()

    def get_info(self):
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
        }
