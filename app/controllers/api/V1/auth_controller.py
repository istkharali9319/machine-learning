from fastapi import APIRouter,Request,Depends
from  fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.services.auth.auth_service import authenticate_user, hash_password, verify_password

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Auth API"],
)

@router.post("/login")
async def auth_login(request:Request,db: Session = Depends(get_db)):
     email = await request.form().get('email').strip()
     password = await request.form().get('password')

    return {"message": "Login endpoint - implement authentication logic here"}

    