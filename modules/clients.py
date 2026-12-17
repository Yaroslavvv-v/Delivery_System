from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.connection import SessionLocal
from models.client import Client


def add_client(client):
    with SessionLocal() as db:
        try:
            db.add(client)
            db.commit()
            db.refresh(client)
            return client
        except IntegrityError:
            db.rollback()
            raise ValueError("Телефон или почта уже зарегистрированы")


def find_client(client_id):
    with SessionLocal() as db:
        return db.get(Client, client_id)


def get_all_clients():
    with SessionLocal() as db:
        return list(db.scalars(select(Client)).all())


def update_client(client_id, name=None, phone=None, email=None):
    with SessionLocal() as db:
        client = db.get(Client, client_id)

        if client is None:
            raise ValueError("Клиент не найден")

        if name is not None:
            client.update_name(name)

        if phone is not None:
            client.update_phone(phone)
        if email is not None:
            client.email = Client(client.name, client.phone, email).email

        try:
            db.commit()
            db.refresh(client)
            return client
        except IntegrityError:
            db.rollback()
            raise ValueError("Телефон или почта уже используются")


def delete_client(client_id):
    with SessionLocal() as db:
        client = db.get(Client, client_id)

        if client is None:
            raise ValueError("Клиент не найден")

        if client.orders:
            raise ValueError("Нельзя удалить клиента с заказами")

        db.delete(client)
        db.commit()
        return True


def search_clients(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Некорректный поисковый запрос")

    with SessionLocal() as db:
        query = select(Client).where(
            Client.name.ilike(f"%{text.strip()}%")
            | Client.phone.ilike(f"%{text.strip()}%")
            | Client.email.ilike(f"%{text.strip()}%")
        )
        return list(db.scalars(query).all())
