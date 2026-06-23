from fastapi import APIRouter,Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from app.core.templates import templates

router = APIRouter(
    prefix="/admin",
    tags=["Admin Categories"],
    include_in_schema=False
)

@router.get("/categories")
def categories_page(request: Request):
    return templates.TemplateResponse(
        'admin/categories/index.html',
        {
            "request": request,
        })

@router.get("/categories/create")
def create_category_page(request:Request):
    return templates.TemplateResponse(
        "admin/categories/create.html",{
            "request": request
        }
    )




