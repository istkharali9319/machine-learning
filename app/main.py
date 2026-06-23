import os

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.exception_handlers import http_exception_handler
from starlette.middleware.sessions import SessionMiddleware

from app.utils.flash import get_flashes, get_errors
from app.controllers.auth import auth_controller, admin_controller, user_controller
from app.controllers.category import category_controller
from app.controllers.pandas import pandas_controller
from app.controllers import pdf_extraction_controller
from app.controllers.ml import linear_regression_controller
from app.routes.web import router as web_router
from app.routes.api import router as api_router

from app.core.templates import templates

app = FastAPI()


# ----------------------------
# Suppress browser sourcemap requests (*.map) — these are dev-only files
# that browsers auto-request; returning 204 keeps logs clean in production.
# ----------------------------
@app.middleware("http")
async def suppress_sourcemaps(request: Request, call_next):
    if request.url.path.endswith(".map"):
        from fastapi.responses import Response
        return Response(status_code=204)
    return await call_next(request)

# ----------------------------
# Request logging (so POST is visible as soon as it arrives)
# ----------------------------
@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f">>> {request.method} {request.url.path}")
    response = await call_next(request)
    return response


# ----------------------------
# Session Middleware
# ----------------------------
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET", "your-super-secret-key"),
    same_site="lax",
    https_only=False,
)

# ----------------------------
# Static Files
# ----------------------------
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# ----------------------------
# Template Global Functions
# ----------------------------
templates.env.globals["get_flashes"] = get_flashes
templates.env.globals["get_errors"] = get_errors

# =====================================================
# HTTP Exception Handler (401, 403, 404)
# =====================================================
@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):

    # 401 - Not authenticated → redirect to login
    if exc.status_code == 401:
        return RedirectResponse(url="/login", status_code=302)

    # 403 - No permission → show custom 403 page
    if exc.status_code == 403:
        return templates.TemplateResponse(
            "errors/403.html",
            {
                "request": request,
                "message": exc.detail
            },
            status_code=403
        )

    # 404 - Not found
    if exc.status_code == 404:
        return templates.TemplateResponse(
            "errors/404.html",
            {
                "request": request
            },
            status_code=404
        )

    # Fallback to default FastAPI JSON handler
    return await http_exception_handler(request, exc)

@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return templates.TemplateResponse(
        "errors/404.html",
        {"request": request},
        status_code=404
    )
# =====================================================
# Global Exception Handler (500 Errors)
# =====================================================
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print("GLOBAL ERROR:", exc)

    return templates.TemplateResponse(
        "errors/500.html",
        {
            "request": request,
            "message": "An unexpected error occurred. Please try again later."
        },
        status_code=500
    )

# =====================================================
# Root Route
# =====================================================
@app.get("/")
def root(request: Request):
    if request.session.get("user_id"):
        return RedirectResponse(url="/admin/dashboard", status_code=302)
    return RedirectResponse(url="/login", status_code=302)


# =====================================================
# Include Routers
# # =====================================================
# app.include_router(auth_controller.router)
# app.include_router(admin_controller.router)
# app.include_router(user_controller.router)
# app.include_router(category_controller.router)
# app.include_router(pdf_extraction_controller.router)
# app.include_router(pandas_controller.router)
# app.include_router(linear_regression_controller.router)
app.include_router(web_router)
app.include_router(api_router,prefix="/api/v1", tags=["API"], include_in_schema=True)