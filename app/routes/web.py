# app/routes/web_routes.py

from fastapi import APIRouter

from app.controllers.auth import auth_controller, admin_controller, user_controller
from app.controllers.category import category_controller
from app.controllers.pandas import pandas_controller
from app.controllers.ml import linear_regression_controller

router = APIRouter()

# Include all web-related routers
router.include_router(auth_controller.router)
router.include_router(admin_controller.router)
router.include_router(user_controller.router)
router.include_router(category_controller.router)
router.include_router(pandas_controller.router)
router.include_router(linear_regression_controller.router)