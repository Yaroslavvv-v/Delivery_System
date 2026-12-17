CREATE TABLE clients (
	id SERIAL NOT NULL,
	name VARCHAR(100) NOT NULL,
	phone VARCHAR(11) NOT NULL,
	email VARCHAR(100) NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (phone),
	UNIQUE (email)
);

CREATE TABLE couriers (
	id SERIAL NOT NULL,
	name VARCHAR(100) NOT NULL,
	phone VARCHAR(11) NOT NULL,
	transport VARCHAR(50) NOT NULL,
	is_available BOOLEAN NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (phone)
);

CREATE TABLE tariffs (
	id SERIAL NOT NULL,
	name VARCHAR(100) NOT NULL,
	base_price FLOAT NOT NULL,
	price_per_km FLOAT NOT NULL,
	PRIMARY KEY (id)
);

CREATE TABLE events (
	id SERIAL NOT NULL,
	moment TIMESTAMP WITH TIME ZONE NOT NULL,
	action VARCHAR NOT NULL,
	entity VARCHAR NOT NULL,
	target INTEGER,
	result VARCHAR NOT NULL,
	before VARCHAR NOT NULL,
	after VARCHAR NOT NULL,
	PRIMARY KEY (id)
);

CREATE TABLE orders (
	id SERIAL NOT NULL,
	created_on DATE,
	client_id INTEGER NOT NULL,
	courier_id INTEGER,
	address VARCHAR(200) NOT NULL,
	description VARCHAR(300) NOT NULL,
	price FLOAT NOT NULL,
	status VARCHAR(30) NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(client_id) REFERENCES clients (id),
	FOREIGN KEY(courier_id) REFERENCES couriers (id)
);

