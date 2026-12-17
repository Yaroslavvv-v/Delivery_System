from math import isfinite


def calculate_delivery_cost(tariff, distance, weight):
    if tariff is None:
        raise ValueError("Тариф не найден")

    if isinstance(distance, bool) or not isinstance(distance, (int, float)):
        raise ValueError("Расстояние должно быть числом")

    if isinstance(weight, bool) or not isinstance(weight, (int, float)):
        raise ValueError("Вес должен быть числом")

    if not isfinite(distance) or distance <= 0:
        raise ValueError("Расстояние должно быть положительным")

    if not isfinite(weight) or weight <= 0:
        raise ValueError("Вес должен быть положительным")

    if weight > 30:
        raise ValueError("Вес заказа превышает допустимый лимит")

    price = tariff.calculate_price(distance)

    if weight > 5:
        price += (weight - 5) * 10

    return round(price, 2)
