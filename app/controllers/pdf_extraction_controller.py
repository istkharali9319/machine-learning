"""
PDF Extraction: upload PDF, extract links, offer both PDF and Excel download.
"""

import csv as _csv
from pathlib import Path
from datetime import datetime

from fastapi import APIRouter, File, Request, UploadFile
from fastapi.responses import RedirectResponse, Response

from app.core.templates import templates
from app.services.pdf_extraction_service import extract_links_from_pdf, build_excel_bytes, store_csv_file
from app.utils.flash import get_flashes

router = APIRouter(
    prefix="/admin",
    tags=["Admin PDF Extraction"],
    include_in_schema=False
)

EXPORT_DIR = Path("app/static/exports/pdf-extraction")


def _error_page(request: Request, message: str, status: int = 500, template: str = "admin/pdf-extraction/upload.html"):
    return templates.TemplateResponse(
        template,
        {"request": request, "error": message},
        status_code=status,
    )


def _get_history() -> list:
    """Return list of processed extractions sorted newest first."""
    history = []
    for xlsx in sorted(EXPORT_DIR.glob("*.xlsx"), key=lambda f: f.stat().st_mtime, reverse=True):
        slug = xlsx.stem
        total = valid = 0
        csv_path = EXPORT_DIR / f"{slug}.csv"
        if csv_path.exists():
            with open(csv_path, newline="", encoding="utf-8") as fh:
                rows = list(_csv.DictReader(fh))
            total = len(rows)
            valid = sum(1 for r in rows if str(r.get("valid", "")).strip().lower() == "yes")
        mtime = xlsx.stat().st_mtime
        history.append({
            "slug":       slug,
            "total":      total,
            "valid":      valid,
            "invalid":    total - valid,
            "has_pdf":    (EXPORT_DIR / f"{slug}.pdf").exists(),
            "created_at": datetime.utcfromtimestamp(mtime).strftime("%d %b %Y %H:%M"),
            "sort_ts":    int(mtime),
        })
    return history


@router.get("/pdf-extraction")
def pdf_extraction_page(request: Request):
    if not request.session.get("user_id"):
        return RedirectResponse("/login", status_code=302)
    flashes = get_flashes(request)
    return templates.TemplateResponse(
        "admin/pdf-extraction/index.html",
        {"request": request, "flashes": flashes, "history": _get_history()},
    )


@router.get("/pdf-extraction/upload")
def pdf_upload_page(request: Request):
    if not request.session.get("user_id"):
        return RedirectResponse("/login", status_code=302)
    return templates.TemplateResponse(
        "admin/pdf-extraction/upload.html",
        {"request": request},
    )


@router.post("/pdf-extraction/process")
async def process_pdf(request: Request, file: UploadFile = File(...)):
    """Accept PDF, extract links, save PDF + Excel + CSV, redirect to results page."""
    if not request.session.get("user_id"):
        return _error_page(request, "Please log in first.", 401)
    if not file or not file.filename or not file.filename.lower().endswith(".pdf"):
        return _error_page(request, "Please upload a PDF file.", 400)

    try:
        content = await file.read()
        if not content:
            return _error_page(request, "Uploaded file is empty.", 400)

        base_name = Path(file.filename).stem if file.filename else "extracted_links"
        slug = f"{base_name}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"

        EXPORT_DIR.mkdir(parents=True, exist_ok=True)

        # Save original PDF
        pdf_save_path = EXPORT_DIR / f"{slug}.pdf"
        pdf_save_path.write_bytes(content)

        # Extract links from saved PDF
        data = extract_links_from_pdf(pdf_save_path)

        # Save CSV + Excel
        store_csv_file(data, EXPORT_DIR / f"{slug}.csv")
        excel_bytes = build_excel_bytes(data)
        (EXPORT_DIR / f"{slug}.xlsx").write_bytes(excel_bytes)

        return RedirectResponse(f"/admin/pdf-extraction?done={slug}", status_code=302)

    except Exception as e:
        print(f"[pdf-extraction] Error: {e}")
        return _error_page(request, str(e), 500)


@router.get("/pdf-extraction/results/{slug}")
def results_page(slug: str, request: Request):
    """Show download buttons for the original PDF and extracted Excel."""
    if not request.session.get("user_id"):
        return RedirectResponse("/login", status_code=302)

    pdf_exists   = (EXPORT_DIR / f"{slug}.pdf").exists()
    excel_exists = (EXPORT_DIR / f"{slug}.xlsx").exists()

    if not pdf_exists and not excel_exists:
        return _error_page(request, "Results not found. Please upload a PDF again.", 404)

    total_links = valid_links = email_count = 0
    csv_path = EXPORT_DIR / f"{slug}.csv"
    if csv_path.exists():
        with open(csv_path, newline="", encoding="utf-8") as fh:
            rows = list(_csv.DictReader(fh))
        total_links = len(rows)
        valid_links = sum(1 for r in rows if str(r.get("valid", "")).strip().lower() == "yes")
        email_count = sum(1 for r in rows if str(r.get("type", "")).strip().lower() == "email")

    url_count = total_links - email_count
    valid_urls = sum(1 for r in rows if str(r.get("type", "")).strip().lower() == "url" and str(r.get("valid", "")).strip().lower() == "yes") if csv_path.exists() else 0

    return templates.TemplateResponse(
        "admin/pdf-extraction/results.html",
        {
            "request":       request,
            "slug":          slug,
            "pdf_exists":    pdf_exists,
            "excel_exists":  excel_exists,
            "total_links":   url_count,
            "valid_links":   valid_urls,
            "invalid_links": url_count - valid_urls,
            "email_count":   email_count,
        },
    )


@router.get("/pdf-extraction/download/pdf/{slug}")
def download_pdf(slug: str, request: Request):
    if not request.session.get("user_id"):
        return RedirectResponse("/login", status_code=302)
    path = EXPORT_DIR / f"{slug}.pdf"
    if not path.exists():
        return _error_page(request, "PDF file not found.", 404)
    return Response(
        content=path.read_bytes(),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{slug}.pdf"'},
    )


@router.get("/pdf-extraction/download/excel/{slug}")
def download_excel(slug: str, request: Request):
    if not request.session.get("user_id"):
        return RedirectResponse("/login", status_code=302)
    path = EXPORT_DIR / f"{slug}.xlsx"
    if not path.exists():
        return _error_page(request, "Excel file not found.", 404)
    return Response(
        content=path.read_bytes(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{slug}.xlsx"'},
    )
