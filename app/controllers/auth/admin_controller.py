from pathlib import Path
import csv

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from app.core.templates import templates
from app.utils.flash import get_flashes

router = APIRouter(tags=["admin"], include_in_schema=False)

CSV_DIR = Path("app/static/exports/pdf-extraction")


def _get_dashboard_stats() -> dict:
    """Aggregate stats from all stored CSV exports."""
    csv_files = sorted(CSV_DIR.glob("*.csv"), key=lambda f: f.stat().st_mtime, reverse=True)

    total_pdfs      = len(csv_files)
    total_links     = 0
    total_valid     = 0
    total_invalid   = 0
    recent_files    = []

    for csv_file in csv_files:
        try:
            with open(csv_file, newline="", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                rows = list(reader)
            file_links   = len(rows)
            file_valid   = sum(1 for r in rows if str(r.get("valid", "")).strip().lower() == "yes")
            file_invalid = file_links - file_valid

            total_links   += file_links
            total_valid   += file_valid
            total_invalid += file_invalid

            if len(recent_files) < 5:
                recent_files.append({
                    "filename": csv_file.stem,
                    "links":    file_links,
                    "valid":    file_valid,
                    "invalid":  file_invalid,
                    "mtime":    csv_file.stat().st_mtime,
                })
        except Exception:
            pass

    valid_pct = round((total_valid / total_links * 100)) if total_links else 0

    return {
        "total_pdfs":    total_pdfs,
        "total_links":   total_links,
        "total_valid":   total_valid,
        "total_invalid": total_invalid,
        "valid_pct":     valid_pct,
        "recent_files":  recent_files,
    }


@router.get("/admin/dashboard")
def dashboard(request: Request):
    if not request.session.get("user_id"):
        return RedirectResponse("/login", status_code=302)
    flashes = get_flashes(request)
    stats   = _get_dashboard_stats()
    return templates.TemplateResponse(
        "admin/dashboard/dashboard.html",
        {"request": request, "flashes": flashes, **stats},
    )
