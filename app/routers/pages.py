from fastapi import APIRouter, Request, Depends, Form, status
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Product
from app.dependencies import get_current_user

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def read_index(
    request: Request, 
    db: Session = Depends(get_db), 
    current_user=Depends(get_current_user),
    brand: str = None,  
    q: str = None       
):
    """
    Главная страница: выводим все товары из базы.
    Поддерживает фильтрацию по бренду (?brand=...) и поиск (?q=...).
    """
    query = db.query(Product)
    
    # Фильтрация по бренду
    if brand:
        query = query.filter(Product.brand == brand)
        
    # Поиск по названию или бренду
    if q:
        query = query.filter(
            (Product.name.ilike(f"%{q}%")) | (Product.brand.ilike(f"%{q}%"))
        )
        
    products = query.all()
    
    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={
            "products": products, 
            "user": current_user, 
            "current_brand": brand,
            "search_query": q  
        }
    )


@router.post("/cart/add/{product_id}")
def add_to_cart(
    product_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    """Добавление товара в корзину (хранится в сессии)"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

    cart = request.session.get("cart", {})
    product_id_str = str(product_id)
    cart[product_id_str] = cart.get(product_id_str, 0) + 1
    request.session["cart"] = cart
    
    referer = request.headers.get("referer", "/")
    return RedirectResponse(url=referer, status_code=status.HTTP_303_SEE_OTHER)


@router.get("/brands", response_class=HTMLResponse)
def brands_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Страница со списком всех брендов"""
    brands = db.query(Product.brand).filter(Product.brand != None, Product.brand != "").distinct().all()
    brands_list = [b[0] for b in brands]
    
    return templates.TemplateResponse(
        request=request,
        name="brands.html",
        context={"user": current_user, "brands": brands_list}
    )


@router.get("/stores", response_class=HTMLResponse)
def stores_page(
    request: Request,
    current_user=Depends(get_current_user)
):
    """Страница с адресом магазина и картой"""
    return templates.TemplateResponse(
        request=request,
        name="stores.html",
        context={"user": current_user}
    )