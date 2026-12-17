from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from models.courier import Courier


def add_courier(courier):
    with SessionLocal() as db:
        try:
            db.add(courier)
            db.commit()
            db.refresh(courier)
            return courier
        except IntegrityError:
            db.rollback()
            raise ValueError("Такой телефон уже зарегистрирован")


def find_courier(courier_id):
    with SessionLocal() as db:
        return db.get(Courier, courier_id)


def get_all_couriers():
    with SessionLocal() as db:
        return list(db.scalars(select(Courier)).all())


def update_courier(courier_id, name=None, phone=None, transport=None):
    with SessionLocal() as db:
        courier = db.get(Courier, courier_id, with_for_update=True)

        if courier is None:
            raise ValueError("Курьер не найден")

        if name is not None:
            if not isinstance(name, str) or not name.strip():
                raise ValueError("Некорректное имя")
            courier.name = name.strip()

        if phone is not None:
            if not isinstance(phone, str) or not phone.strip():
                raise ValueError("Некорректный телефон")
            courier.phone = phone.strip()

        if transport is not None:
            courier.change_transport(transport)

        try:
            db.commit()
            db.refresh(courier)
            return courier
        except IntegrityError:
            db.rollback()
            raise ValueError("Телефон уже используется")


def set_courier_availability(courier_id, status):
    with SessionLocal() as db:
        courier = db.get(Courier, courier_id, with_for_update=True)

        if courier is None:
            raise ValueError("Курьер не найден")

        if status and any(o.status in ("Назначен", "В пути") for o in courier.orders):
            raise ValueError("Есть активный заказ")
        courier.change_availability(status)
        db.commit()
        db.refresh(courier)
        return courier


def find_available_couriers():
    with SessionLocal() as db:
        query = select(Courier).where(Courier.is_available.is_(True))
        return list(db.scalars(query).all())


def delete_courier(courier_id):
    with SessionLocal() as db:
        courier = db.get(Courier, courier_id, with_for_update=True)

        if courier is None:
            raise ValueError("Курьер не найден")

        if courier.orders:
            raise ValueError("Нельзя удалить курьера, у которого есть заказы")

        db.delete(courier)
        db.commit()
        return True
