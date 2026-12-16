def add_courier(couriers, courier):
    for item in couriers:
        if item.phone == courier.phone:
            raise ValueError("Такой телефон уже зарегистрирован")

    couriers.append(courier)
    return courier


def find_courier(couriers, courier_id):
    for courier in couriers:
        if courier.id == courier_id:
            return courier

    return None


def update_courier(couriers, courier_id, name=None, phone=None, transport=None):
    courier = find_courier(couriers, courier_id)

    if courier is None:
        raise ValueError("Курьер не найден")

    if name is not None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Некорректное имя")
        courier.name = name.strip()

    if phone is not None:
        for item in couriers:
            if item.id != courier_id and item.phone == phone:
                raise ValueError("Телефон уже используется")

        if not isinstance(phone, str) or not phone.strip():
            raise ValueError("Некорректный телефон")

        courier.phone = phone.strip()

    if transport is not None:
        courier.change_transport(transport)

    return courier


def set_courier_availability(couriers, courier_id, status):
    courier = find_courier(couriers, courier_id)

    if courier is None:
        raise ValueError("Курьер не найден")

    courier.change_availability(status)
    return courier


def find_available_couriers(couriers):
    return [
        courier for courier in couriers
        if courier.is_available
    ]
