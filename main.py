import os, secrets, csv
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    flash,
    Response,
    session,
    abort,
)
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from database.connection import SessionLocal, init_db
from models import Client, Courier, Order, Tariff, Event
from modules import clients, couriers, orders, reports
from algorithms.delivery_cost import calculate_delivery_cost

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
pages = {
    "orders": "Заказы",
    "clients": "Клиенты",
    "couriers": "Курьеры",
    "tariffs": "Тарифы",
    "stats": "Аналитика",
    "events": "Журнал",
}
actions = {
    "Назначить": orders.assign_courier,
    "В путь": orders.start_delivery,
    "Завершить": orders.complete_order,
    "Отменить": orders.cancel_order,
}


@app.get("/")
def index():
    return redirect("/orders")


@app.get("/<page>")
def view(page):
    if page not in pages:
        abort(404)
    session.setdefault("token", secrets.token_urlsafe(24))
    a = request.args
    data = {}
    try:
        if page in ("orders", "stats"):
            rows = reports.orders(a)
            metrics, groups = reports.stats(rows)
            data.update(rows=rows, metrics=metrics, groups=groups)
        if page == "events":
            data["rows"] = reports.events(a)
        if page in ("orders", "tariffs"):
            with SessionLocal() as db:
                data["rates"] = db.scalars(select(Tariff).order_by(Tariff.id)).all()
        if page == "orders":
            data.update(
                clients=clients.get_all_clients(), couriers=couriers.get_all_couriers()
            )
        if page in ("clients", "couriers"):
            people = (
                clients.get_all_clients()
                if page == "clients"
                else couriers.get_all_couriers()
            )
            data["rows"] = [
                p
                for p in people
                if a.get("q", "").strip().casefold()
                in " ".join(map(str, p.get_info().values())).casefold()
                and (
                    not a.get("available")
                    or str(getattr(p, "is_available", None)) == a["available"]
                )
            ]
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect("/" + page)
    return render_template(
        "index.html", page=page, pages=pages, a=a, statuses=Order.statuses, **data
    )


def number(key):
    try:
        return float(request.form.get(key, "").replace(",", "."))
    except ValueError:
        raise ValueError("Проверьте числовые поля")


def identifier(key):
    raw = request.form.get(key, "")
    if not raw.isdecimal() or len(raw) > 10 or not 0 < int(raw) <= 2147483647:
        raise ValueError("Некорректный номер записи")
    return int(raw)


def change(page, action, pk):
    f = request.form
    if page == "orders":
        if action in actions and pk:
            obj = actions[action](pk)
            return (
                "Назначен курьер " + obj.name if action == "Назначить" else obj.status
            )
        if action != "Создать":
            raise ValueError("Неизвестная операция")
        with SessionLocal() as db:
            rate = db.get(Tariff, identifier("rate"))
            price = calculate_delivery_cost(rate, number("distance"), number("weight"))
        o = orders.add_order(
            Order(
                identifier("client_id"), f.get("address"), f.get("description"), price
            )
        )
        return f"Заказ №{o.id} создан · {price:.2f} ₽"
    if page == "tariffs" and action == "Создать":
        from math import isfinite

        rate = Tariff(f.get("name"), number("base"), number("km"))
        if not all(map(isfinite, [rate.base_price, rate.price_per_km])):
            raise ValueError("Проверьте цены")
        with SessionLocal.begin() as db:
            if db.scalar(select(Tariff).where(Tariff.name == rate.name)):
                raise ValueError("Тариф уже существует")
            db.add(rate)
        return "Тариф создан"
    if page not in ("clients", "couriers"):
        raise ValueError("Недопустимая операция")
    client = page == "clients"
    if action == "Удалить" and pk:
        (clients.delete_client if client else couriers.delete_courier)(pk)
        return "Запись удалена"
    if action == "Доступность" and pk and not client:
        couriers.set_courier_availability(pk, f.get("available") == "1")
        return "Доступность изменена"
    name, phone = f.get("name"), f.get("phone", "")
    if not phone.isascii() or not phone.isdigit() or len(phone) > 11:
        raise ValueError("Телефон содержит от 1 до 11 цифр")
    if client:
        obj = Client(name, phone, f.get("email"))
        if pk:
            clients.update_client(pk, obj.name, obj.phone, obj.email)
        else:
            clients.add_client(obj)
    else:
        obj = Courier(name, phone, f.get("transport"))
        if pk:
            couriers.update_courier(pk, obj.name, obj.phone, obj.transport)
        else:
            couriers.add_courier(obj)
    return "Изменения сохранены"


@app.post("/<page>")
def save(page):
    if page not in pages:
        abort(404)
    if not session.get("token") or request.form.get("token") != session["token"]:
        flash("Обновите страницу и повторите действие", "error")
        return redirect("/" + page)
    action = request.form.get("action", "")
    pk = None
    try:
        pk = identifier("id") if request.form.get("id") else None
        if action not in ("Создать", "Сохранить", "Доступность", "Удалить", *actions):
            raise ValueError("Недопустимое действие")
        if action != "Создать" and not pk:
            raise ValueError("Укажите запись")
        flash(change(page, action, pk))
    except (ValueError, SQLAlchemyError) as exc:
        flash(
            (
                str(exc)
                if isinstance(exc, ValueError)
                else "Не удалось сохранить запись. Проверьте длину полей и связи."
            ),
            "error",
        )
        with SessionLocal.begin() as db:
            db.add(
                Event(
                    entity={
                        "orders": "Заказ",
                        "clients": "Клиент",
                        "couriers": "Курьер",
                        "tariffs": "Тариф",
                    }.get(page, page),
                    action=action[:40],
                    target=pk,
                    result="Ошибка",
                    before="",
                    after="",
                )
            )
    return redirect(request.full_path)


@app.get("/export/<kind>")
def download(kind):
    if kind not in ("all", "orders", "stats"):
        abort(404)
    try:
        rows = reports.orders({} if kind == "all" else request.args)
        return Response(
            reports.export(rows, kind == "stats"),
            content_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename={kind}.csv"},
        )
    except (ValueError, SQLAlchemyError, OSError, csv.Error):
        flash("Не удалось сформировать CSV. Проверьте фильтры и подключение.", "error")
        return redirect("/orders")


@app.errorhandler(SQLAlchemyError)
def unavailable(exc):
    return "Хранилище недоступно. Проверьте подключение и схему БД.", 503


if __name__ == "__main__":
    init_db()
    app.run()
