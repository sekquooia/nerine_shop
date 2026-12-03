from app.database import SessionLocal, engine, Base
from app.models import User, Product
from app.auth import get_password_hash

# Создаем таблицы, если их нет
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# 1. Создаем администратора (логин: admin, пароль: admin123)
admin = db.query(User).filter(User.username == "admin").first()
if not admin:
    admin = User(
        username="admin",
        hashed_password=get_password_hash("admin123"),
        is_admin=True
    )
    db.add(admin)
    print("Админ создан: логин=admin, пароль=admin123")

# 2. Добавляем тестовые товары 
if db.query(Product).count() == 0:
    products = [
        Product(name="PANDORA PARFUM #5", brand="Pandora", description="Парфюмерная вода", price=1592, image_url="https://via.placeholder.com/200x250?text=Pandora"),
        Product(name="ESSENTIAL PARFUMS PARIS Velvet Iris", brand="Essential Parfums", description="Парфюмерная вода", price=13178, image_url="https://via.placeholder.com/200x250?text=Velvet"),
        Product(name="Etro ETRA ETRO", brand="Etro", description="Туалетная вода", price=7350, image_url="https://via.placeholder.com/200x250?text=Etro"),
        Product(name="BYBOZO HORMONE OF HAPPINESS", brand="Bybozo", description="Парфюмерный набор", price=12900, image_url="https://via.placeholder.com/200x250?text=Bybozo"),
        Product(name="CHRISTINE LAVOISIER Parfums Elle 18 Cherry desire", brand="Christine Lavoisier", description="Духи", price=1512, image_url="https://via.placeholder.com/200x250?text=Elle18"),
        Product(name="Preparfumer Cherry Gourmet", brand="Preparfumer", description="Духи", price=3990, image_url="https://via.placeholder.com/200x250?text=Cherry"),
    ]
    db.add_all(products)
    print(f"Добавлено {len(products)} тестовых товаров.")

db.commit()
db.close()
print("База данных успешно инициализирована!")