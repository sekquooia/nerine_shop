import os
import uuid
from fastapi import APIRouter, Request, Depends, Form, HTTPException, status, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Product, User
from app.dependencies import require_admin

router = APIRouter(
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(require_admin)]
)

templates = Jinja2Templates(directory="app/templates")

# Папка, куда будем сохранять картинки
UPLOAD_DIR = "app/static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("", response_class=HTMLResponse)
def admin_dashboard(
    request: Request, 
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin)
):
    """Главная страница админки: список товаров и пользователей"""
    products = db.query(Product).all()
    users = db.query(User).all()
    
    return templates.TemplateResponse(
        request=request,
        name="admin/dashboard.html",
        context={"products": products, "users": users, "user": current_admin}
    )


@router.get("/product/create", response_class=HTMLResponse)
def create_product_page(
    request: Request,
    current_admin: User = Depends(require_admin)
):
    """Страница добавления нового товара"""
    return templates.TemplateResponse(
        request=request,
        name="admin/product_form.html",
        context={"product": None, "user": current_admin, "action": "Создать"}
    )


@router.post("/product/create")
def create_product(
    name: str = Form(...),
    brand: str = Form(""),
    description: str = Form(""),
    price: float = Form(...),
    image_url: str = Form(""),           # Ссылка на картинку (текстом)
    image_file: UploadFile = File(None), # Файл с компьютера
    db: Session = Depends(get_db)
):
    """Обработка формы создания товара с загрузкой картинки или ссылкой"""
    
    final_image_url = image_url  # Сначала берем ссылку
    
    # Если загружен файл, то он имеет приоритет над ссылкой
    if image_file and image_file.filename:
        file_extension = image_file.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4().hex}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        # Сохраняем файл на диск
        with open(file_path, "wb") as buffer:
            buffer.write(image_file.file.read())
            
        final_image_url = f"/static/uploads/{unique_filename}"

    new_product = Product(
        name=name,
        brand=brand,
        description=description,
        price=price,
        image_url=final_image_url
    )
    db.add(new_product)
    db.commit()
    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/product/edit/{product_id}", response_class=HTMLResponse)
def edit_product_page(
    product_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin)
):
    """Страница редактирования существующего товара"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
        
    return templates.TemplateResponse(
        request=request,
        name="admin/product_form.html",
        context={"product": product, "user": current_admin, "action": "Сохранить"}
    )


@router.post("/product/edit/{product_id}")
def edit_product(
    product_id: int,
    name: str = Form(...),
    brand: str = Form(""),
    description: str = Form(""),
    price: float = Form(...),
    image_url: str = Form(""),           # Ссылка на картинку
    image_file: UploadFile = File(None), # Файл
    db: Session = Depends(get_db)
):
    """Обработка формы редактирования товара"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    product.name = name
    product.brand = brand
    product.description = description
    product.price = price
    
    # Если загружен новый файл, то обновляем картинку файлом
    if image_file and image_file.filename:
        file_extension = image_file.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4().hex}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        with open(file_path, "wb") as buffer:
            buffer.write(image_file.file.read())
            
        product.image_url = f"/static/uploads/{unique_filename}"
    # Если файла нет, но есть текстовая ссылка - берем её
    elif image_url:
        product.image_url = image_url
    
    db.commit()
    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/product/delete/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    """Удаление товара"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if product:
        db.delete(product)
        db.commit()
    return RedirectResponse(url="/admin", status_code=status.HTTP_303_SEE_OTHER)