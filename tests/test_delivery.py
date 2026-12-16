import pytest

from models.client import Client
from models.courier import Courier
from models.order import Order
from models.tariff import Tariff

from modules.clients import add_client, find_client, delete_client
from modules.couriers import add_courier, find_available_couriers
from modules.orders import add_order, assign_courier, cancel_order

from algorithms.delivery_cost import calculate_delivery_cost
from algorithms.courier_assignment import assign_best_courier


def test_add_client():
    clients = []
    client = Client("Иван", "12345", "ivan@mail.ru")
    add_client(clients, client)
    assert len(clients) == 1


def test_duplicate_client():
    clients = []
    add_client(clients, Client("Иван", "12345", "ivan@mail.ru"))

    with pytest.raises(ValueError):
        add_client(clients, Client("Анна", "12345", "anna@mail.ru"))


def test_invalid_client():
    with pytest.raises(ValueError):
        Client("", "12345", "ivan@mail.ru")


def test_find_client():
    clients = [Client("Иван", "12345", "ivan@mail.ru")]
    clients[0].id = 1
    assert find_client(clients, 1) == clients[0]


def test_delete_client():
    clients = [Client("Иван", "12345", "ivan@mail.ru")]
    clients[0].id = 1
    delete_client(clients, 1)
    assert len(clients) == 0


def test_calculate_cost():
    tariff = Tariff("Стандарт", 100, 20)
    assert calculate_delivery_cost(tariff, 5, 3) == 200


def test_invalid_distance():
    tariff = Tariff("Стандарт", 100, 20)

    with pytest.raises(ValueError):
        calculate_delivery_cost(tariff, -5, 3)


def test_weight_limit():
    tariff = Tariff("Стандарт", 100, 20)

    with pytest.raises(ValueError):
        calculate_delivery_cost(tariff, 5, 31)


def test_assign_courier():
    courier = Courier("Алексей", "12345", "Велосипед")
    courier.id = 1

    order = Order(1, "Москва", "Продукты", 200)
    order.id = 1

    order.assign_courier(courier)

    assert order.courier_id == 1
    assert courier.is_available is False


def test_no_available_courier():
    courier = Courier("Алексей", "12345", "Велосипед")
    courier.id = 1
    courier.change_availability(False)

    with pytest.raises(ValueError):
        assign_best_courier([courier], [])


def test_cancel_order():
    courier = Courier("Алексей", "12345", "Велосипед")
    courier.id = 1

    order = Order(1, "Москва", "Продукты", 200)
    order.id = 1
    order.assign_courier(courier)

    cancel_order([order], 1, [courier])

    assert order.status == "Отменён"
    assert courier.is_available is True


def test_empty_couriers():
    with pytest.raises(ValueError):
        assign_best_courier([], [])
