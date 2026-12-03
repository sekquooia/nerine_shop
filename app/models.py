from sqlalchemy import Column, Integer, String, Float, Boolean, Text
from app.database import Base


class User(Base):
    """Модель пользователя (для админов и клиентов)"""
    __tablename__ = "users" # Имя таблицы в БД

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False) # Логин (уникальный)
    hashed_password = Column(String, nullable=False) # Храним ТОЛЬКО хеш пароля!
    is_admin = Column(Boolean, default=False) # Флаг администратора
    display_name = Column(String, nullable=True)  # Имя для отображения
    email = Column(String, nullable=True)  # Почта
    phone = Column(String, nullable=True)  # Телефон
    address = Column(Text, nullable=True)  # Адрес доставки

class Product(Base):
    """Модель товара (парфюмерия)"""
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False) # Название парфюма
    brand = Column(String, nullable=True) # Бренд
    description = Column(Text, nullable=True) # Описание или тип 
    price = Column(Float, nullable=False) # Цена (число с плавающей точкой)
    image_url = Column(String, nullable=True) # Ссылка на картинку


class Order(Base):
    """Модель заказа (сохраняем историю покупок)"""
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)  # ID пользователя, который сделал заказ
    total_price = Column(Float, nullable=False) # Общая сумма
    address = Column(Text, nullable=False)  # Адрес доставки на момент заказа
    phone = Column(String, nullable=True)   # Телефон на момент заказа
    created_at = Column(String, nullable=False) # Дата заказа 
    items_json = Column(Text, nullable=False)   