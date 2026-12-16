def add_client(clients, client):
    for item in clients:
        if item.phone == client.phone:
            raise ValueError("Такой телефон уже зарегистрирован")

        if item.email == client.email:
            raise ValueError("Такая почта уже зарегистрирована")

    clients.append(client)
    return client


def find_client(clients, client_id):
    for client in clients:
        if client.id == client_id:
            return client

    return None


def update_client(clients, client_id, name=None, phone=None):
    client = find_client(clients, client_id)

    if client is None:
        raise ValueError("Клиент не найден")

    if name is not None:
        client.update_name(name)

    if phone is not None:
        for item in clients:
            if item.id != client_id and item.phone == phone:
                raise ValueError("Телефон уже используется")

        client.update_phone(phone)

    return client


def delete_client(clients, client_id):
    client = find_client(clients, client_id)

    if client is None:
        raise ValueError("Клиент не найден")

    clients.remove(client)
    return True


def search_clients(clients, text):
    if not isinstance(text, str):
        raise ValueError("Поисковый запрос должен быть строкой")

    text = text.strip().lower()

    if not text:
        raise ValueError("Пустой поисковый запрос")

    return [
        client for client in clients
        if text in client.name.lower()
        or text in client.phone.lower()
        or text in client.email.lower()
    ]
