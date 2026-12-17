from algorithms.courier_assignment import assign_best_courier
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from models.order import Order
from models.courier import Courier
from models.client import Client


def add_order(order):
    with SessionLocal() as db:
        if db.get(Client, order.client_id) is None:
            raise ValueError("Клиент не найден")

        try:
            db.add(order)
            db.commit()
            db.refresh(order)
            return order
        except IntegrityError:
            db.rollback()
            raise ValueError("Не удалось сохранить заказ")


def find_order(order_id):
    with SessionLocal() as db:
        return db.get(Order, order_id)


def get_all_orders():
    with SessionLocal() as db:
        return list(db.scalars(select(Order)).all())


def assign_courier(order_id):
    with SessionLocal() as db:
        order = db.get(Order, order_id, with_for_update=True)

        if order is None:
            raise ValueError("Заказ не найден")

        if order.status != "Новый":
            raise ValueError("Нельзя назначить курьера для этого заказа")

        candidates = db.scalars(
            select(Courier)
            .where(Courier.is_available.is_(True))
            .order_by(Courier.id)
            .with_for_update()
        ).all()
        courier = assign_best_courier(list(candidates), list(db.scalars(select(Order))))

        order.assign_courier(courier)

        db.commit()
        db.refresh(order)

        return courier


def cancel_order(order_id):
    with SessionLocal() as db:
        order = db.get(Order, order_id, with_for_update=True)

        if order is None:
            raise ValueError("Заказ не найден")

        if order.status in ["Доставлен", "Отменён"]:
            raise ValueError("Нельзя отменить этот заказ")

        if order.courier_id is not None:
            courier = db.get(Courier, order.courier_id)

            if courier is not None:
                courier.change_availability(True)

            order.courier_id = None

        order.change_status("Отменён")

        db.commit()
        db.refresh(order)

        return order


def start_delivery(order_id):
    with SessionLocal() as db:
        order = db.get(Order, order_id, with_for_update=True)

        if order is None:
            raise ValueError("Заказ не найден")

        order.change_status("В пути")

        db.commit()
        db.refresh(order)

        return order


def complete_order(order_id):
    with SessionLocal() as db:
        order = db.get(Order, order_id, with_for_update=True)

        if order is None:
            raise ValueError("Заказ не найден")

        order.change_status("Доставлен")

        if order.courier_id is not None:
            courier = db.get(Courier, order.courier_id)

            if courier is not None:
                courier.change_availability(True)

        db.commit()
        db.refresh(order)

        return order


def filter_orders_by_status(status):
    if status not in Order.statuses:
        raise ValueError("Некорректный статус заказа")

    with SessionLocal() as db:
        query = select(Order).where(Order.status == status)
        return list(db.scalars(query).all())


def search_orders(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Некорректный поисковый запрос")

    with SessionLocal() as db:
        query = select(Order).where(
            Order.address.ilike(f"%{text.strip()}%")
            | Order.description.ilike(f"%{text.strip()}%")
        )
        return list(db.scalars(query).all())
