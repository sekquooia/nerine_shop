from pydantic import BaseModel, Field

class UserRegister(BaseModel):
    """Схема для валидации формы регистрации"""
    username: str = Field(..., min_length=3, max_length=50, description="Логин пользователя")
    password: str = Field(..., min_length=6, description="Пароль (минимум 6 символов)")

class UserLogin(BaseModel):
    """Схема для валидации формы входа"""
    username: str
    password: str