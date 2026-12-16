def add_order(orders, order):
    if order.price <= 0:
        raise ValueError("Стоимость должна быть положительной")

    orders.append(order)
    return order


def find_order(orders, order_id):
    for order in orders:
        if order.id == order_id:
            return order
    return None


def cancel_order(orders, order_id, couriers):
    order = find_order(orders, order_id)

    if order is None:
        raise ValueError("Заказ не найден")

    if order.status in ["Доставлен", "Отменён"]:
        raise ValueError("Нельзя отменить этот заказ")

    if order.courier_id is not None:
        for courier in couriers:
            if courier.id == order.courier_id:
                courier.change_availability(True)
                break

    order.change_status("Отменён")
    order.courier_id = None

    return order


def assign_courier(orders, order_id, couriers):
    order = find_order(orders, order_id)

    if order is None:
        raise ValueError("Заказ не найден")

    for courier in couriers:
        if courier.is_available:
            order.assign_courier(courier)
            return courier

    raise ValueError("Нет свободных курьеров")


def complete_order(orders, order_id, couriers):
    order = find_order(orders, order_id)

    if order is None:
        raise ValueError("Заказ не найден")

    order.change_status("Доставлен")

    for courier in couriers:
        if courier.id == order.courier_id:
            courier.change_availability(True)
            break

    return order
