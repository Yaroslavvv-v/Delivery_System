import csv, io
from datetime import date
from collections import Counter
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from database.connection import SessionLocal
from models import Order, Event


def period(args):
    try:
        start, end = [
            date.fromisoformat(args[k]) if args.get(k) else None
            for k in ("start", "end")
        ]
    except ValueError:
        raise ValueError("Проверьте даты")
    if start and end and start > end:
        raise ValueError("Начало периода позже окончания")
    return start, end


def orders(args):
    start, end = period(args)
    query = select(Order).options(joinedload(Order.client), joinedload(Order.courier))
    if start:
        query = query.where(Order.created_on >= start)
    if end:
        query = query.where(Order.created_on <= end)
    if args.get("status"):
        if args["status"] not in Order.statuses:
            raise ValueError("Неизвестный статус")
        query = query.where(Order.status == args["status"])
    for key in ("client_id", "courier_id"):
        if args.get(key):
            if not args[key].isdecimal() or len(args[key]) > 10:
                raise ValueError("Проверьте номер")
            query = query.where(getattr(Order, key) == int(args[key]))
    field = {"date": Order.created_on, "price": Order.price, "id": Order.id}.get(
        args.get("sort") or "date"
    )
    if field is None:
        raise ValueError("Выберите поле сортировки")
    direction = "asc" if args.get("direction") == "asc" else "desc"
    query = query.order_by(
        getattr(field, direction)().nulls_last(), getattr(Order.id, direction)()
    )
    text = args.get("q", "").strip().casefold()
    with SessionLocal() as db:
        return [
            o
            for o in db.scalars(query)
            if not text
            or any(
                text in v.casefold()
                for v in (
                    str(o.id),
                    o.address,
                    o.description,
                    o.client.name,
                    o.client.phone,
                    o.courier.name if o.courier else "",
                )
            )
        ]


def stats(rows):
    counts = Counter(o.status for o in rows)
    people = Counter(f"{o.courier.name} · {o.courier_id}" for o in rows if o.courier)
    total = round(sum(o.price for o in rows if o.status == "Доставлен"), 2)
    metrics = {
        "Всего заказов": len(rows),
        "Доставлено": counts["Доставлен"],
        "В работе": counts["Назначен"] + counts["В пути"],
        "Отменено": counts["Отменён"],
        "Клиентов": len({o.client_id for o in rows}),
        "Выручка, ₽": total,
    }
    return metrics, {
        "По статусам": dict(counts.most_common()),
        "По курьерам": dict(people.most_common()),
    }


def events(args):
    query = select(Event).order_by(Event.id.desc())
    for key in ("action", "entity", "result"):
        if args.get(key):
            query = query.where(getattr(Event, key) == args[key])
    with SessionLocal() as db:
        return list(db.scalars(query))


def export(rows, analytic=False):
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, delimiter=";")

    def write(*cells):
        writer.writerow(
            [
                (
                    "'" + v
                    if isinstance(v, str)
                    and v.lstrip().startswith(("=", "+", "-", "@"))
                    else v
                )
                for v in cells
            ]
        )

    if analytic:
        metrics, groups = stats(rows)
        write("Раздел", "Показатель", "Значение")
        for group, data in {"Итоги": metrics, **groups}.items():
            for label, n in data.items():
                write(group, label, n)
    else:
        write(
            "Номер",
            "Дата",
            "Клиент",
            "Курьер",
            "Адрес",
            "Описание",
            "Статус",
            "Стоимость, руб.",
        )
        for o in rows:
            write(
                o.id,
                o.created_on,
                o.client.name,
                o.courier.name if o.courier else "",
                o.address,
                o.description,
                o.status,
                f"{o.price:.2f}".replace(".", ","),
            )
    return buf.getvalue().encode("utf-8-sig")
