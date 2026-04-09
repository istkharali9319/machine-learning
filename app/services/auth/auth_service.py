from sqlalchemy import func
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password:str):
    return pwd_context.hash(password)

def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)

def authenticate_user(db: Session, email: str, password: str):
    email_norm = (email or "").strip().lower()
    user = db.query(User).filter(
        func.lower(User.email) == email_norm,
        User.status == 1,
        User.deleted_at.is_(None),
    ).first()

    if not user:
        return None

    if not verify_password(password, user.password):
        return None

    return user
