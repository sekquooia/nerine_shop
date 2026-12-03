from fastapi import Request, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    """
    Достает ID пользователя из сессии (cookie). 
    Если пользователь не залогинен, возвращает None.
    """
    user_id = request.session.get("user_id")
    if user_id is None:
        return None
    
    # Ищем пользователя в БД по ID из сессии
    user = db.query(User).filter(User.id == user_id).first()
    return user

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Зависимость для защиты админки. 
    Если пользователь не залогинен ИЛИ не является админом — выбрасываем ошибку 403.
    """
    if current_user is None:
        # Если не залогинен, отправляем на страницу входа 
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER, 
            headers={"Location": "/login"}
        )
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="У вас нет прав администратора"
        )
    return current_user