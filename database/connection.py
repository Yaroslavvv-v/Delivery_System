import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

database_url = TEST_DATABASE_URL if os.getenv("TESTING") == "1" else DATABASE_URL

if not database_url:
    raise ValueError("Не задан URL базы данных в файле .env")

engine = create_engine(database_url)

SessionLocal = sessionmaker(
    autocommit=False, autoflush=False, expire_on_commit=False, bind=engine
)


def init_db():
    from models import Base

    Base.metadata.create_all(engine)


from sqlalchemy import event, inspect
from models import Event, Order, Client, Courier, Tariff


@event.listens_for(SessionLocal, "after_flush")
def audit(session, context):
    names = {Client: "Клиент", Courier: "Курьер", Order: "Заказ", Tariff: "Тариф"}
    for obj in [*session.new, *session.dirty, *session.deleted]:
        if type(obj) not in names:
            continue
        creating, deleting = obj in session.new, obj in session.deleted
        before, after = [], []
        for col in inspect(obj).mapper.column_attrs:
            key = col.key
            history = inspect(obj).attrs[key].history
            if not (creating or deleting or history.has_changes()):
                continue
            current = getattr(obj, key)
            if not creating:
                old = history.deleted[0] if history.deleted else current
                before.append(f"{key}={old}")
            if not deleting:
                after.append(f"{key}={current}")
        if before or after:
            action = "Создание" if creating else "Удаление" if deleting else "Изменение"
            session.add(
                Event(
                    action=action,
                    entity=names[type(obj)],
                    target=obj.id,
                    result="Успешно",
                    before=", ".join(before),
                    after=", ".join(after),
                )
            )
