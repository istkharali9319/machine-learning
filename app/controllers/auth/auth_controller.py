import re
from fastapi import APIRouter, Request, Form, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.auth.auth_service import authenticate_user, hash_password, verify_password
from app.services.auth.user_service import register_user, get_user_by_id, update_user
from app.utils.flash import flash,get_flashes
from app.core.templates import templates    
router = APIRouter(tags=["auth"],include_in_schema=False)

@router.get("/login")
def login_page(request: Request):
    # Session is the source of truth (not admin_id cookie — stale cookies caused redirect loops / silent failures).
    if request.session.get("user_id"):
        return RedirectResponse("/admin/dashboard", status_code=302)

    return templates.TemplateResponse(
        "auth/login.html",
        {"request": request},
    )

@router.post("/login")
async def login_action(
    request: Request,
    db: Session = Depends(get_db)
):
    form = await request.form()
    email = (form.get("email") or "").strip()
    password = form.get("password") or ""

    errors = []
    if not email:
        errors.append("Email field is required!")

    if not password:
        errors.append("Password field is required!")

    if errors:
        return templates.TemplateResponse(
            "auth/login.html",
            {
                "request": request,
                "errors": errors,
                "old_email": email
            }
        )
    
    user = authenticate_user(db, email, password)

    if not user:
        flash(request, "Invalid email or password.", "danger")
        return RedirectResponse("/login", status_code=302)

    # Store user in session
    request.session['user_id'] = user.id
    request.session['name'] = user.name
    request.session['email'] = user.email
    request.session['role'] = user.role
    
    response = RedirectResponse("/admin/dashboard", status_code=302)
    # Clear legacy cookie so old clients do not skip /login while session is empty.
    response.delete_cookie("admin_id")
    return response

@router.get("/logout")
def logout(request: Request):
    response = RedirectResponse("/login", status_code=302)
    request.session.clear()
    response.delete_cookie("admin_id")
    return response

@router.get('/forgot-password')
def forgot_password_page(request: Request):
    if request.session.get("user_id"):
        return RedirectResponse("/admin/dashboard", status_code=302)
    
    return templates.TemplateResponse("auth/forgot-password.html", {"request": request})

@router.get('/reset-password')
def reset_password_page(request: Request):
    if request.session.get("user_id"):
        return RedirectResponse("/admin/dashboard", status_code=302)
    
    return templates.TemplateResponse("auth/reset-password.html", {"request": request})

@router.get("/admin/change-password")
def change_password_page(request: Request):
    flashes = get_flashes(request)

    return templates.TemplateResponse(
        "auth/change-password.html", 
        {
            "request": request,
            "flashes": flashes,
            }
        )

@router.post("/admin/change-password")
async def change_password_action(
    request: Request, 
    db: Session = Depends(get_db)):

    form = await request.form()
    current_password = form.get("current_password") or ""
    new_password = form.get("new_password") or ""
    confirm_password = form.get("confirm_password") or ""

    errors = []

    if not current_password:
        errors.append("Current password is required!")

    if not new_password:
        errors.append("New password is required!")

    if not confirm_password:
        errors.append("Confirm password is required!")

    if new_password != confirm_password:
        errors.append("New password and confirm password do not match!")

    if len(new_password) < 6:
        errors.append("New password must be at least 6 characters long!")

    if errors:
        return templates.TemplateResponse(
            "auth/change-password.html",
            {
                "request": request,
                "errors": errors
            }
        )

    user_id = request.session.get('user_id')
    user = get_user_by_id(db, user_id)
    
    if not verify_password(current_password, user.password):
        flash(request, "Current password is incorrect.", "danger")
        return RedirectResponse("/admin/change-password", status_code=302)

    hashed_new_password = hash_password(new_password)
    update_user(db, user, hashed_new_password)

    flash(request, "Password changed successfully.", "success")
    return RedirectResponse("/admin/change-password", status_code=302)