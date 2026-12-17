from datetime import date, timedelta
from sqlalchemy import select
from database.connection import SessionLocal, init_db
from models import Client, Courier, Order, Tariff
from algorithms.delivery_cost import calculate_delivery_cost


def seed():
    with SessionLocal.begin() as db:
        if any(
            db.scalar(select(m.id).limit(1)) for m in (Client, Courier, Order, Tariff)
        ):
            raise ValueError("Демо требует пустую базу")
        clients = [
            Client(n, f"0000000000{i}", f"test{i}@example.org")
            for i, n in enumerate(["Маяк", "Север", "Орбита", "Атлас", "Липа", "Линия"])
        ]
        couriers = [
            Courier(n, f"0000000010{i}", t)
            for i, (n, t) in enumerate(
                zip(
                    ["Сокол", "Стриж", "Ветер", "Искра", "Луч", "Волна"],
                    ["Авто", "Вело", "Пешком"] * 2,
                )
            )
        ]
        rates = [Tariff("Стандарт", 120, 20), Tariff("Экспресс", 250, 35)]
        db.add_all(clients + couriers + rates)
        db.flush()
        for i in range(36):
            o = Order(
                clients[i % 6].id,
                ["Лесная", "Садовая", "Мирная", "Полевая"][i % 4] + f", {i+1}",
                ["Документы", "Цветы", "Книги", "Посылка", "Одежда"][i % 5],
                calculate_delivery_cost(rates[i % 2], 1 + i % 12, 1 + i % 9),
            )
            o.created_on = date.today() - timedelta(days=(35 - i) // 2)
            if i < 24:
                if i % 6 == 0:
                    o.change_status("Отменён")
                else:
                    c = couriers[(i + i // 6) % 6]
                    o.assign_courier(c)
                    o.change_status("В пути")
                    o.change_status("Доставлен")
                    c.change_availability(True)
            elif i in (30, 31, 32):
                o.assign_courier(couriers[i - 30])
                if i == 31:
                    o.change_status("В пути")
            db.add(o)


if __name__ == "__main__":
    init_db()
    seed()
    print("Создано 36 заказов")
