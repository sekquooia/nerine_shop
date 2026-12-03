from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from app.database import engine, Base
from app.routers import pages
from app.routers.auth_router import router as auth_router
from app.routers.admin_router import router as admin_router 
from app.routers.profile_router import router as profile_router 
from app.routers.cart_router import router as cart_router 

# Создаем таблицы в БД 
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Nerine Parfum Shop")

# Подключаем middleware для сессий 
app.add_middleware(SessionMiddleware, secret_key="super-secret-key-for-nerine-shop-12345")

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from app.database import engine, Base
from app.routers import pages

# Создаем таблицы в БД
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Nerine Parfum Shop")

# Подключаем middleware для сессий
app.add_middleware(SessionMiddleware, secret_key="super-secret-key-for-nerine-shop-12345")

# Подключаем статику (CSS, JS, изображения)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Подключаем роутеры
app.include_router(pages.router)
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(profile_router)
app.include_router(cart_router)