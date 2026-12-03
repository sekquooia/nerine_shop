from passlib.context import CryptContext

# Настраиваем контекст для хеширования, используем bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """Превращает обычный пароль в хеш (для сохранения в БД)"""
# bcrypt имеет ограничение на длину пароля в 72 байта, чтобы избежать ошибок с длинными паролями, обрезаем его.
    return pwd_context.hash(password[:72])

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет, совпадает ли введенный пароль с хешем из БД"""
    return pwd_context.verify(plain_password[:72], hashed_password)