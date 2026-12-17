import csv, io
import pytest
from sqlalchemy import select, func
from main import app, pages
from database.connection import SessionLocal, engine
from models import Order, Event
from modules import reports
from demo import seed


@pytest.fixture
def web():
    seed()
    app.testing = True
    with app.test_client() as browser:
        browser.get("/orders")
        with browser.session_transaction() as state:
            browser.token = state["token"]
        yield browser


@pytest.mark.parametrize("page", pages)
def test_empty(page):
    assert app.test_client().get("/" + page).status_code == 200


def test_totals(web):
    metrics, groups = reports.stats(reports.orders({}))
    with SessionLocal() as db:
        revenue = db.scalar(
            select(func.sum(Order.price)).where(Order.status == "Доставлен")
        )
    assert list(metrics.values()) == [36, 20, 3, 4, 6, revenue]
    assert sum(groups["По курьерам"].values()) == 23


def test_period(web):
    today = str(reports.orders({})[0].created_on)
    assert len(reports.orders({"start": today, "end": today})) == 2
    with pytest.raises(ValueError):
        reports.orders({"start": "2026-03-01", "end": "2026-01-01"})
    assert reports.stats([])[0]["Выручка, ₽"] == 0


def test_export(web):
    def read(path):
        data = web.get("/export/" + path).data
        assert data.startswith(b"\xef\xbb\xbf")
        return list(csv.reader(io.StringIO(data.decode("utf-8-sig")), delimiter=";"))

    assert len(read("all")) == 37
    rows = read("orders?q=лесНАЯ&status=Отменён")
    assert len(rows) == 3 and all(
        "Лесная" in r[4] and r[6] == "Отменён" for r in rows[1:]
    )
    assert ["Итоги", "Доставлено", "20"] in read("stats")
    assert len(read("orders?q=абракадабра")) == 1
    assert web.get("/export/orders?start=bad").status_code == 302


def test_sort_filters(web):
    rows = reports.orders({"sort": "price", "direction": "asc"})
    assert [o.price for o in rows] == sorted(o.price for o in rows)
    assert [o.id for o in rows] == [o.id for o in reports.orders({"sort": "price"})][
        ::-1
    ]
    o = reports.orders({"status": "В пути"})[0]
    assert [
        r.id
        for r in reports.orders(
            {
                "courier_id": str(o.courier_id),
                "client_id": str(o.client_id),
                "status": o.status,
                "q": o.client.name,
            }
        )
    ] == [o.id]


def test_flow(web):
    pk = reports.orders({})[0].id

    def act(action):
        return web.post(
            "/orders",
            data=dict(token=web.token, id=pk, action=action),
            follow_redirects=True,
        ).text

    assert "Назначен курьер" in act("Назначить")
    assert "Нельзя назначить" in act("Назначить")
    assert len(reports.events({"result": "Ошибка"})) == 1
    act("В путь")
    act("Завершить")
    if engine.dialect.name == "postgresql":
        engine.dispose()
    log = reports.events({"entity": "Заказ", "action": "Изменение"})
    assert "В пути" in log[0].before and "Доставлен" in log[0].after
    assert len(log) == 3
    assert reports.stats(reports.orders({}))[0]["Доставлено"] == 21


def test_rejected(web):
    assert (
        web.post(
            "/orders",
            data=dict(token=web.token, action="Создать", rate=1, weight=31, distance=1),
            follow_redirects=True,
        ).status_code
        == 200
    )
    assert len(reports.orders({})) == 36
    assert web.get("/orders?start=wrong").status_code == 302
    assert (
        web.post(
            "/orders",
            data=dict(token=web.token, id=2147483647, action="Назначить"),
            follow_redirects=True,
        ).text.find("Заказ не найден")
        >= 0
    )


@pytest.mark.parametrize(
    "page,extra",
    [("clients", {"email": "unit@example.org"}), ("couriers", {"transport": "Авто"})],
)
def test_directory(web, page, extra):
    def send(action, pk="", name="Тест"):
        return web.post(
            "/" + page,
            data=dict(
                token=web.token,
                id=pk,
                name=name,
                phone="12345678901",
                action=action,
                **extra
            ),
            follow_redirects=True,
        ).text

    assert "Изменения сохранены" in send("Создать")
    pk = reports.events({})[0].target
    assert "зарегистрирован" in send("Создать")
    assert "Новое имя" in send("Сохранить", pk, "Новое имя")
    assert "Запись удалена" in send("Удалить", pk)


def test_order_form(web):
    from models import Tariff

    row = reports.orders({})[0]
    with SessionLocal() as db:
        rate = db.scalar(select(Tariff.id).where(Tariff.name == "Стандарт"))

    def create(weight):
        return web.post(
            "/orders",
            data=dict(
                token=web.token,
                action="Создать",
                client_id=row.client_id,
                rate=rate,
                weight=weight,
                distance=2,
                address="Парк",
                description="Груз",
            ),
            follow_redirects=True,
        ).text

    assert "превышает" in create(31)
    assert "170.00" in create(6)
    assert len(reports.orders({})) == 37
