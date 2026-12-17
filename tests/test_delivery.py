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
    client = Client("Иван", "12345", "ivan@mail.ru")
    add_client(client)
    assert find_client(client.id).name == client.name


def test_duplicate_client():
    add_client(Client("Иван", "12345", "ivan@mail.ru"))

    with pytest.raises(ValueError):
        add_client(Client("Анна", "12345", "anna@mail.ru"))


def test_invalid_client():
    with pytest.raises(ValueError):
        Client("", "12345", "ivan@mail.ru")


def test_find_client():
    c = add_client(Client("Тест", "12345", "test@example.org"))
    assert find_client(c.id).email == c.email


def test_delete_client():
    c = add_client(Client("Тест", "12345", "test@example.org"))
    delete_client(c.id)
    assert find_client(c.id) is None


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
    from modules.couriers import add_courier, find_courier

    c = add_client(Client("Тест", "12345", "test@example.org"))
    k = add_courier(Courier("Курьер", "12345", "Авто"))
    o = add_order(Order(c.id, "Адрес", "Груз", 100))
    assign_courier(o.id)
    assert cancel_order(o.id).status == "Отменён"
    assert find_courier(k.id).is_available


def test_busy_flag_regression():
    k = Courier("Курьер", "12345", "Авто")
    k.id = 2
    o = Order(1, "Адрес", "Груз", 100)
    o.assign_courier(k)
    k.is_available = True
    with pytest.raises(ValueError):
        assign_best_courier([k], [o])


@pytest.mark.parametrize("weight,expected", [(5, 200), (6, 210), (30, 450)])
def test_limits(weight, expected):
    assert calculate_delivery_cost(Tariff("Тест", 100, 20), 5, weight) == expected


def test_empty_couriers():
    with pytest.raises(ValueError):
        assign_best_courier([], [])
