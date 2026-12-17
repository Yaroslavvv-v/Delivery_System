"""Два сценария на изолированной базе в памяти."""

import os

os.environ["DATABASE_URL"] = "sqlite://"
from database.connection import init_db
from modules.clients import add_client
from modules.couriers import add_courier
from modules.orders import (
    add_order,
    assign_courier,
    start_delivery,
    complete_order,
    cancel_order,
)
from models import Client, Courier, Order, Tariff
from algorithms.delivery_cost import calculate_delivery_cost

if __name__ == "__main__":
    init_db()
    c = add_client(Client("Тест", "00000000000", "demo@example.org"))
    add_courier(Courier("Луч", "00000000001", "Вело"))
    for weight in (5, 6, 30):
        price = calculate_delivery_cost(Tariff("Базовый", 100, 20), 5, weight)
        o = add_order(Order(c.id, "Лесная", "Книги", price))
        k = assign_courier(o.id)
        if weight == 30:
            result = cancel_order(o.id)
        else:
            start_delivery(o.id)
            result = complete_order(o.id)
        print(weight, price, k.name, result.status)
