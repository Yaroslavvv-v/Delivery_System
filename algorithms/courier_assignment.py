def assign_best_courier(couriers, orders):
    if not isinstance(couriers, list) or not isinstance(orders, list):
        raise ValueError("Некорректные данные")

    available = [
        courier for courier in couriers
        if courier.is_available
    ]

    if not available:
        raise ValueError("Нет свободных курьеров")

    def get_load(courier):
        return sum(
            1 for order in orders
            if order.courier_id == courier.id
            and order.status in ["Назначен", "В пути"]
        )

    courier = min(available, key=get_load)

    if get_load(courier) > 0:
        raise ValueError("Нет свободных курьеров без активных заказов")

    return courier
