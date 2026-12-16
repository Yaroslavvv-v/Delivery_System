from models.client import Client
from models.courier import Courier
from models.order import Order
from models.tariff import Tariff

from modules.clients import add_client
from modules.couriers import add_courier
from modules.orders import add_order

from algorithms.delivery_cost import calculate_delivery_cost
from algorithms.courier_assignment import assign_best_courier


clients = []
couriers = []
orders = []

client1 = Client("Иван Петров", "+79991112233", "ivan@mail.ru")
client2 = Client("Анна Смирнова", "+79992223344", "anna@mail.ru")

courier1 = Courier("Алексей", "+79993334455", "Велосипед")
courier2 = Courier("Дмитрий", "+79994445566", "Автомобиль")

client1.id = 1
client2.id = 2
courier1.id = 1
courier2.id = 2

add_client(clients, client1)
add_client(clients, client2)

add_courier(couriers, courier1)
add_courier(couriers, courier2)

tariff = Tariff("Стандарт", 100, 20)

print("ПРИМЕРЫ РАСЧЁТА ДОСТАВКИ")

print(calculate_delivery_cost(tariff, 5, 3))
print(calculate_delivery_cost(tariff, 10, 8))
print(calculate_delivery_cost(tariff, 2, 1))

order1 = Order(1, "Москва, ул. Ленина, 10", "Продукты", 200)
order2 = Order(2, "Москва, ул. Пушкина, 5", "Документы", 300)

order1.id = 1
order2.id = 2

add_order(orders, order1)
add_order(orders, order2)

selected_courier = assign_best_courier(couriers, orders)

print("ВЫБРАННЫЙ КУРЬЕР")
print(selected_courier.get_info())
