from fastapi import Depends, HTTPException, Request, status
from app.dependencies.auth import get_current_user

def require_role(role: str):
    def role_dependency(current_user = Depends(get_current_user)):
        if current_user.role != role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission"
            )
        return current_user
    
    return role_dependency