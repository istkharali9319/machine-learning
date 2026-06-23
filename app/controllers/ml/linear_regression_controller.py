from fastapi import APIRouter, Request
from typing import Optional
from fastapi.responses import RedirectResponse
from app.core.templates import templates
import app.ml.house.predict as house_predict

router = APIRouter(
    prefix="/admin/machine-learning",
    tags=["Machine Learning"],
    include_in_schema=False
)

# ── ML Hub ────────────────────────────────────────────────────────────────────

@router.get('')
@router.get('/')
def ml_index(request: Request):
    return templates.TemplateResponse("admin/ml/index.html", {"request": request})

# ── House Price Prediction ────────────────────────────────────────────────────

@router.get('/house-price-prediction')
def house_price_page(request: Request, price: Optional[float] = None):
    return templates.TemplateResponse("admin/ml/house-price-prediction.html", {
        "request": request,
        "prediction": price,
        "area": request.query_params.get("area"),
        "bedrooms": request.query_params.get("bedrooms"),
    })

@router.post('/house-price-prediction')
async def house_price_predict(request: Request):
    form = await request.form()
    area = (form.get("area") or "").strip()
    bedrooms = (form.get("bedrooms") or "").strip()

    errors = []
    if not area:
        errors.append("Area field is required.")
    if not bedrooms:
        errors.append("Bedrooms field is required.")

    if errors:
        return templates.TemplateResponse("admin/ml/house-price-prediction.html", {
            "request": request,
            "errors": errors,
            "old_area": area,
            "old_bedrooms": bedrooms,
        })

    price = house_predict.predict_price(int(area), int(bedrooms))
    return RedirectResponse(
        url=f"/admin/machine-learning/house-price-prediction?price={price}&area={area}&bedrooms={bedrooms}",
        status_code=302
    )

# ── Sales Price Prediction ────────────────────────────────────────────────────

@router.get('/sales-price-prediction')
def sales_price_page(request: Request, prediction: Optional[float] = None):
    return templates.TemplateResponse("admin/ml/sales-price-prediction.html", {
        "request": request,
        "prediction": prediction,
    })

@router.post('/sales-price-prediction')
async def sales_price_predict(request: Request):
    form = await request.form()
    category   = (form.get("category") or "").strip()
    units_sold = (form.get("units_sold") or "").strip()
    unit_price = (form.get("unit_price") or "").strip()

    errors = []
    if not category:
        errors.append("Product category is required.")
    if not units_sold:
        errors.append("Units sold is required.")
    if not unit_price:
        errors.append("Unit price is required.")

    if errors:
        return templates.TemplateResponse("admin/ml/sales-price-prediction.html", {
            "request": request,
            "errors": errors,
            "category": category,
            "units_sold": units_sold,
            "unit_price": unit_price,
        })

    # Simple revenue estimate: units × price × (1 - discount/100)
    discount = float(form.get("discount") or 0)
    revenue = float(units_sold) * float(unit_price) * (1 - discount / 100)
    return RedirectResponse(
        url=f"/admin/machine-learning/sales-price-prediction?prediction={revenue:.2f}",
        status_code=302
    )

# ── Student Score Prediction ──────────────────────────────────────────────────

@router.get('/student-score-prediction')
def student_score_page(request: Request, prediction: Optional[float] = None):
    return templates.TemplateResponse("admin/ml/student-score-prediction.html", {
        "request": request,
        "prediction": prediction,
    })

@router.post('/student-score-prediction')
async def student_score_predict(request: Request):
    form = await request.form()
    age         = (form.get("age") or "").strip()
    study_hours = (form.get("study_hours") or "").strip()

    errors = []
    if not age:
        errors.append("Age is required.")
    if not study_hours:
        errors.append("Study hours is required.")

    if errors:
        return templates.TemplateResponse("admin/ml/student-score-prediction.html", {
            "request": request,
            "errors": errors,
            "age": age,
            "study_hours": study_hours,
        })

    # Simple heuristic estimate until a trained model is wired in
    prev_score    = float(form.get("prev_score") or 60)
    attendance    = float(form.get("attendance") or 75)
    study_h       = float(study_hours)
    score = min(100, prev_score * 0.5 + study_h * 0.8 + attendance * 0.1)
    return RedirectResponse(
        url=f"/admin/machine-learning/student-score-prediction?prediction={score:.1f}",
        status_code=302
    )

