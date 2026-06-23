from email.mime import image
from fastapi import APIRouter,Request ,Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from app.database.connection import get_db
from app.models.user import User
from sqlalchemy.orm import Session
from app.services.auth.user_service import get_users,delete_user,register_user,get_user_by_id,update_user
from app.utils.flash import flash,get_flashes, set_errors
from fastapi import UploadFile, File
from app.utils.file_upload import save_image
from app.core.templates import templates
from app.validator.user_validator import validate_user_create
from app.dependencies.role_checker import require_role 

router = APIRouter(
    prefix="/admin",
    tags=["Admin Users"],
    include_in_schema=False
)

@router.get("/profile")
def profile_page(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    user = get_user_by_id(db, user_id)
    if not user:
        return RedirectResponse("/login", status_code=302)
    flashes = get_flashes(request)
    return templates.TemplateResponse(
        "admin/users/profile.html",
        {"request": request, "user": user, "flashes": flashes}
    )

@router.post("/profile/update")
async def profile_update(request: Request, image: UploadFile = File(None), db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=302)
    user = get_user_by_id(db, user_id)
    if not user:
        return RedirectResponse("/login", status_code=302)

    form = await request.form()
    name = (form.get("name") or "").strip()
    email = (form.get("email") or "").strip()

    errors = []
    if not name:
        errors.append("Name is required.")
    if not email:
        errors.append("Email is required.")

    image_path = None
    if image and image.filename:
        image_path, image_error = save_image(image)
        if image_error:
            errors.append(image_error)

    if errors:
        from app.utils.flash import set_errors
        set_errors(request, errors)
        return RedirectResponse("/admin/profile", status_code=303)

    update_user(db, user, name=name, email=email)
    if image_path:
        user.image = image_path
        db.commit()
        db.refresh(user)

    # Keep session in sync
    request.session["name"] = user.name
    request.session["email"] = user.email

    flash(request, "Profile updated successfully.", "success")
    return RedirectResponse("/admin/profile", status_code=303)

@router.get("/users")
def users_page(request: Request, db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):

    flashes = get_flashes(request)
    users = get_users(db)
    return templates.TemplateResponse(
        'admin/users/index.html',
        {
            "request": request,
            "flashes": flashes,
            "users": users
        })

@router.get("/users/create")
def user_page(request: Request, current_user = Depends(require_role("admin"))):
    form_data = request.session.pop("form_data", {})
    return templates.TemplateResponse(
        "admin/users/create.html",
        {
            "request": request,
            "form_data": form_data
        }
    )

@router.post("/users/store")
async def store_user(request: Request, image: UploadFile = File(None), db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):
    form = await request.form()
    name = (form.get("name") or "").strip()
    email = (form.get("email") or "").strip()
    password  = (form.get("password") or "").strip()
    role = form.get("role") or "user"

    errors = validate_user_create(name, email, password,image=None)

    if errors:
        request.session["form_data"] = {
            "name": name,
            "email": email
        }

        set_errors(request, errors)

        return RedirectResponse(
            "/admin/users/create",
            status_code=303
        )
    
    image_path = None

    if image and image.filename:
        image_path, image_error = save_image(image)

        if image_error:
            request.session["form_data"] = {
                "name": name,
                "email": email
            }
            set_errors(request, [image_error])
            return RedirectResponse("/admin/users/create", status_code=303)

    new_user = register_user(
        db,
        name,
        email,
        role,
        password,
        image=image_path,
       
    )

    if new_user:
        flash(
            request,
            "User created successfully with default password: 'defaultpassword'. Please change it after first login.",
            "success"
        )
        return RedirectResponse("/admin/users", status_code=303)

    flash(request, "Email already exists. Please use a different email.", "danger")
    return RedirectResponse("/admin/users/create", status_code=303)

@router.get("/users/{user_id}/edit")
def edit_user(request: Request, user_id: int, db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):
    user = get_user_by_id(db,user_id)
    if not user:
        flash(request, "User not found.", "danger")
        return RedirectResponse("/admin/users", status_code=303)

    form_data = request.session.pop("form_data", {
        "name": user.name,
        "email": user.email
    })

    return templates.TemplateResponse(
        "admin/users/edit.html",
        {
            "request": request,
            "user": user,
            "form_data": form_data
        }
    )
@router.post("/users/{user_id}/update")
async def update_user_route(request: Request, user_id: int, image: UploadFile = File(None), db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):
    user = get_user_by_id(db,user_id)
    if not user:
        flash(request, "User not found.", "danger")
        return RedirectResponse("/admin/users", status_code=303)

    form = await request.form()
    name = (form.get("name") or "").strip()
    email = (form.get("email") or "").strip()
    role = form.get('role') or user.role

    errors = []

    if not name:
        errors.append("Name field is required!")

    if not email:
        errors.append("Email field is required!")

    image_path = None
    if image and image.filename:
        image_path, image_error = save_image(image)
        if image_error:
            errors.append(image_error)

    if errors:
        request.session["form_data"] = {
            "name": name,
            "email": email
        }

        set_errors(request, errors)

        return RedirectResponse(
            "/admin/users/{user_id}/edit",
            status_code=303
        )

    update_user(db,user, name=name, email=email,role=role)
    
    if image_path:
        user.image = image_path
        db.commit()
        db.refresh(user)

    flash(request, "User updated successfully.", "success")
    return RedirectResponse("/admin/users", status_code=303)

@router.post("/users/{user_id}/delete")
def delete_user_route(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role("admin"))
):
    is_deleted = delete_user(db,user_id)

    if is_deleted:
        flash(request, "User deleted successfully.", "success")
    else:
        flash(request, "User not found.", "danger")

    return RedirectResponse("/admin/users", status_code=303)