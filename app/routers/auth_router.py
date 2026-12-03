from fastapi import APIRouter, Request, Depends, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.auth import get_password_hash, verify_password

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    """Отображает страницу регистрации"""
    return templates.TemplateResponse(request=request, name="register.html", context={"error": None})

@router.post("/register")
def register_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Обрабатывает форму регистрации.
    Если логин занят — возвращает ошибку. Иначе создает пользователя и редиректит на вход.
    """
    # Проверяем, есть ли уже такой пользователь
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        return templates.TemplateResponse(
            request=request, 
            name="register.html", 
            context={"error": "Пользователь с таким логином уже существует"}
        )

    # Создаем нового пользователя (пароль хешируем!)
    new_user = User(
        username=username,
        hashed_password=get_password_hash(password),
        is_admin=False  # По умолчанию все новые пользователи — не админы
    )
    db.add(new_user)
    db.commit()

    # После регистрации отправляем на страницу входа
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    """Отображает страницу входа"""
    return templates.TemplateResponse(request=request, name="login.html", context={"error": None})

@router.post("/login")
def login_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Обрабатывает форму входа.
    Если данные верны — записывает ID пользователя в сессию (cookie).
    """
    # Ищем пользователя по логину
    user = db.query(User).filter(User.username == username).first()
    
    # Проверяем, существует ли пользователь и совпадает ли пароль
    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse(
            request=request, 
            name="login.html", 
            context={"error": "Неверный логин или пароль"}
        )

    # Записываем ID пользователя в сессию (в зашифрованную cookie)
    request.session["user_id"] = user.id
    
    # Если это админ — редиректим в админку
    if user.is_admin:
        return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/logout")
def logout_user(request: Request):
    """Выход из аккаунта: очищаем сессию"""
    request.session.clear()
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)