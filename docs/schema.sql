-- Таблица пользователей
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    is_admin BOOLEAN DEFAULT FALSE,
    display_name VARCHAR,
    email VARCHAR,
    phone VARCHAR,
    address TEXT
);

-- Таблица товаров
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR NOT NULL,
    brand VARCHAR,
    description TEXT,
    price FLOAT NOT NULL,
    image_url VARCHAR
);

-- Таблица заказов
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    total_price FLOAT NOT NULL,
    address TEXT NOT NULL,
    phone VARCHAR,
    created_at VARCHAR NOT NULL,
    items_json TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id)
);