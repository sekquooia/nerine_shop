from fastapi import APIRouter, Request, Depends, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Order  
from app.dependencies import get_current_user

router = APIRouter(prefix="/profile", tags=["profile"])
templates = Jinja2Templates(directory="app/templates")

@router.get("", response_class=HTMLResponse)
def profile_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Страница личного кабинета. Доступна только авторизованным."""
    # Если не залогинен — отправляем на страницу входа
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    # Получаем заказы пользователя 
    user_orders = db.query(Order).filter(Order.user_id == current_user.id).order_by(Order.id.desc()).all()
    
    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={"user": current_user, "success": False, "orders": user_orders}
    )

@router.post("")
def update_profile(
    request: Request,
    display_name: str = Form(""),
    email: str = Form(""),
    phone: str = Form(""),
    address: str = Form(""),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Обновление данных профиля"""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

    # Обновляем поля пользователя в БД
    current_user.display_name = display_name
    current_user.email = email
    current_user.phone = phone
    current_user.address = address
    
    db.commit()
    db.refresh(current_user)

    # После обновления снова загружаем заказы, чтобы передать в шаблон
    user_orders = db.query(Order).filter(Order.user_id == current_user.id).order_by(Order.id.desc()).all()

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={"user": current_user, "success": True, "orders": user_orders}
    )