from collections import Counter
from models import Courier, Order


def assign_best_courier(couriers, orders):
    if (
        not isinstance(couriers, list)
        or not isinstance(orders, list)
        or not all(isinstance(c, Courier) for c in couriers)
        or not all(isinstance(o, Order) for o in orders)
    ):
        raise ValueError("Некорректные данные")
    busy = {o.courier_id for o in orders if o.status in ("Назначен", "В пути")}
    done = Counter(o.courier_id for o in orders if o.status == "Доставлен")
    free = [c for c in couriers if c.is_available and c.id not in busy]
    if not free:
        raise ValueError("Нет свободных курьеров")
    return min(free, key=lambda c: (done[c.id], c.id or 0))
