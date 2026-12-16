from models.client import Client
from models.courier import Courier
from models.order import Order
from models.tariff import Tariff

from modules.clients import add_client
from modules.couriers import add_courier
from modules.orders import add_order, assign_courier, complete_order, cancel_order

from algorithms.delivery_cost import calculate_delivery_cost


def scenario_one():
    clients = []
    couriers = []
    orders = []

    client = Client("Иван Петров", "+79991112233", "ivan@mail.ru")
    client.id = 1

    courier = Courier("Алексей", "+79993334455", "Велосипед")
    courier.id = 1

    tariff = Tariff("Стандарт", 100, 20)

    add_client(clients, client)
    add_courier(couriers, courier)

    price = calculate_delivery_cost(tariff, 5, 3)

    order = Order(client.id, "Москва, Ленина 10", "Продукты", price)
    order.id = 1

    add_order(orders, order)
    assign_courier(orders, order.id, couriers)

    print("Сценарий 1")
    print("Стоимость:", price)
    print("Заказ:", order.get_info())
    print("Курьер:", courier.get_info())


def scenario_two():
    couriers = []
    orders = []

    courier = Courier("Дмитрий", "+79994445566", "Автомобиль")
    courier.id = 2

    courier2 = Courier("Сергей", "+79995556677", "Велосипед")
    courier2.id = 3

    add_courier(couriers, courier)
    add_courier(couriers, courier2)

    order = Order(1, "Москва, Пушкина 5", "Документы", 200)
    order.id = 2

    add_order(orders, order)
    assign_courier(orders, order.id, couriers)

    complete_order(orders, order.id, couriers)

    print("Сценарий 2")
    print("Заказ завершён:", order.get_info())
    print("Курьеры:", [item.get_info() for item in couriers])


if __name__ == "__main__":
    scenario_one()
    scenario_two()
