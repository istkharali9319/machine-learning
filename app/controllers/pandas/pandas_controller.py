from fastapi import APIRouter,Request
from fastapi.responses import RedirectResponse
from app.core.templates import templates
import pandas as pd

router = APIRouter(
    prefix="/admin/pandas",
    tags = ["Pandas"]
)
CSV_FILE_PATH="app/static/files/students.xlsx"
@router.get("/preview")
def preview_page(request:Request):
    df = pd.read_excel(CSV_FILE_PATH)
    return templates.TemplateResponse("admin/pandas/preview.html",{
        "request":request,
        "data":df.to_dict(orient="records"),
        "shape":df.shape
    })
