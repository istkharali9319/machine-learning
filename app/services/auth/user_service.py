from sqlalchemy.orm import Session
from passlib.context import CryptContext
from app.models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password:str):
    return pwd_context.hash(password)

def register_user(db: Session,name: str,email: str,role: str,password: str,image: str = None):
    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        return None
    
    hashed_password = hash_password(password)
    new_user = User(name=name,email=email,role=role,password=hashed_password,image=image)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def get_user_by_id(db: Session,user_id: int): 
    return db.query(User).filter( User.id == user_id, User.status == 1, User.deleted_at.is_(None) ).first()

def update_user(db: Session,user: User, name: str = None, email: str = None,role: str = None,password: str = None): 
    if name: user.name = name
    if email: user.email = email
    if role: user.role = role
    if password: user.password = hash_password(password)
    db.commit()
    db.refresh(user)
    return user

def get_users(db: Session):
    return db.query(User).filter(User.deleted_at.is_(None)).all()
    
def delete_user(db: Session,user: id):
    user = db.query(User).filter(User.id == user).first()
    if not user:
        return False
    
    db.delete(user)
    db.commit()
    return True

def get_current_user(db: Session ,user_id: int):
    if not user_id:
        return None
    user = get_user_by_id(db, int(user_id))
    
    return user