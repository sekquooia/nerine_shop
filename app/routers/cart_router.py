import json
from datetime import datetime
from fastapi import APIRouter, Request, Depends, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Product, Order
from app.dependencies import get_current_user

router = APIRouter(prefix="/cart", tags=["cart"])
templates = Jinja2Templates(directory="app/templates")


@router.get("", response_class=HTMLResponse)
def cart_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Страница корзины"""
    cart_dict = request.session.get("cart", {})

    cart_items = []
    total_price = 0

    for product_id_str, quantity in cart_dict.items():
        product = db.query(Product).filter(Product.id == int(product_id_str)).first()
        if product:
            item_total = product.price * quantity
            total_price += item_total
            cart_items.append({
                "product": product,
                "quantity": quantity,
                "item_total": item_total
            })

    return templates.TemplateResponse(
        request=request,
        name="cart.html",
        context={
            "cart_items": cart_items,
            "total_price": total_price,
            "user": current_user
        }
    )


@router.post("/update/{product_id}")
def update_cart(
    product_id: int,
    request: Request,
    action: str = Form(...),
    db: Session = Depends(get_db)
):
    """Увеличение или уменьшение количества товара в корзине"""
    cart = request.session.get("cart", {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        if action == "plus":
            cart[product_id_str] += 1
        elif action == "minus":
            cart[product_id_str] -= 1
            if cart[product_id_str] <= 0:
                del cart[product_id_str]

    request.session["cart"] = cart
    return RedirectResponse(url="/cart", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/remove/{product_id}")
def remove_from_cart(product_id: int, request: Request):
    """Полное удаление товара из корзины"""
    cart = request.session.get("cart", {})
    product_id_str = str(product_id)

    if product_id_str in cart:
        del cart[product_id_str]

    request.session["cart"] = cart
    return RedirectResponse(url="/cart", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/checkout", response_class=HTMLResponse)
def checkout_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Страница оформления заказа"""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

    cart_dict = request.session.get("cart", {})
    if not cart_dict:
        return RedirectResponse(url="/cart", status_code=status.HTTP_303_SEE_OTHER)

    total_price = 0
    for product_id_str, quantity in cart_dict.items():
        product = db.query(Product).filter(Product.id == int(product_id_str)).first()
        if product:
            total_price += product.price * quantity

    return templates.TemplateResponse(
        request=request,
        name="checkout.html",
        context={
            "user": current_user,
            "total_price": total_price
        }
    )


@router.post("/checkout")
def process_checkout(
    request: Request,
    address: str = Form(...),
    phone: str = Form(""),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Обработка заказа: сохраняем в БД и очищаем корзину"""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

    cart_dict = request.session.get("cart", {})
    if not cart_dict:
        return RedirectResponse(url="/cart", status_code=status.HTTP_303_SEE_OTHER)

    items_list = []
    total_price = 0
    for product_id_str, quantity in cart_dict.items():
        product = db.query(Product).filter(Product.id == int(product_id_str)).first()
        if product:
            total_price += product.price * quantity
            items_list.append({
                "product_id": product.id,
                "name": product.name,
                "price": product.price,
                "quantity": quantity
            })

    new_order = Order(
        user_id=current_user.id,
        total_price=total_price,
        address=address,
        phone=phone,
        created_at=datetime.now().strftime("%d.%m.%Y %H:%M"),
        items_json=json.dumps(items_list, ensure_ascii=False)
    )
    db.add(new_order)
    db.commit()

    request.session["cart"] = {}

    return templates.TemplateResponse(
        request=request,
        name="checkout_success.html",
        context={"user": current_user, "order_id": new_order.id}
    )