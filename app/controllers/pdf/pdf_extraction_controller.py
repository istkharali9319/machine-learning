"""
PDF Extraction: upload PDF, extract links/emails, download Excel.
"""

import asyncio
import logging
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Request, UploadFile
from fastapi.responses import JSONResponse, RedirectResponse, Response

from app.core.templates import templates
# from app.services.pdf_extraction_service import (
#     extract_from_pdf,
#     export_to_dataframe,
#     write_excel_with_formatting,
# )

# logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/admin",
    tags=["Admin PDF Extraction"],
    include_in_schema=False
)


def _require_admin(request: Request):
    """Redirect to login if not authenticated."""
    if not request.session.get("user_id"):
        return RedirectResponse("/login", status_code=302)
    return None


@router.get("/pdf-extraction/ping")
def pdf_extraction_ping():
    """Verify the server is running and this app is loaded. Open in browser or curl."""
    # logger.info("GET /admin/pdf-extraction/ping")
    return JSONResponse({"ok": True, "message": "PDF extraction app is running"})

@router.get("/pdf-extraction")
def pdf_extraction_page(request: Request):
    """Show the PDF upload form."""
    redirect = _require_admin(request)
    if redirect:
        return redirect
    return templates.TemplateResponse(
        "admin/pdf-extraction/index.html",
        {"request": request},
    )



@router.post("/pdf-extraction/process")
async def process_pdf(request: Request, file: UploadFile = File(...)):
    """Accept PDF upload, extract links, return Excel file."""
   