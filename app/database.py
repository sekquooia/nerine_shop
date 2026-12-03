from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# 1. Строка подключения к бд
SQLALCHEMY_DATABASE_URL = "sqlite:///./nerine.db"

# 2. Создаем движок (engine)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# 3. Создаем фабрику сессий 
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Базовый класс для наших моделей
class Base(DeclarativeBase):
    pass

# 5. Зависимость для FastAPI, открывает сессию БД перед запросом и закрывает её после, чтобы не было утечек памяти.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()