from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.dialects.mysql import ENUM
from sqlalchemy.sql import func
from app.database.base import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    status = Column(Integer, default=1)  # 1=active, 0=inactive
    image = Column(String(255), nullable=True)
    role = Column(ENUM("admin", "user"),
            nullable=False,
            server_default="user"
    )

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    deleted_at = Column(DateTime, nullable=True)
