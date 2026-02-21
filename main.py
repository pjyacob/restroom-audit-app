"""Janitorial Restroom Audit App - FastAPI Main Application."""

from datetime import date, datetime, timedelta
from typing import Optional

from fastapi import FastAPI, Request, Depends, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from database import get_db, init_db
from models import Audit, RATING_SCALE, WAREHOUSE_AREAS, AUDIT_TASKS

# Initialize app
app = FastAPI(title="Restroom Audit App", version="1.0.0")

# Templates
templates = Jinja2Templates(directory="templates")

# Initialize database on startup
@app.on_event("startup")
def startup():
    init_db()


# ============================================================================
# DASHBOARD
# ============================================================================

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    """Main dashboard showing recent audits and stats."""
    # Get recent audits
    recent_audits = db.query(Audit).order_by(desc(Audit.audit_date), desc(Audit.created_at)).limit(10).all()
    
    # Get stats
    total_audits = db.query(func.count(Audit.id)).scalar() or 0
    
    # This week's audits
    week_start = date.today() - timedelta(days=date.today().weekday())
    week_audits = db.query(func.count(Audit.id)).filter(Audit.audit_date >= week_start).scalar() or 0
    
    # Average score (all time)
    if total_audits > 0:
        all_audits = db.query(Audit).all()
        avg_score = sum(a.overall_score for a in all_audits) / len(all_audits)
    else:
        avg_score = 0
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "audits": recent_audits,
        "total_audits": total_audits,
        "week_audits": week_audits,
        "avg_score": round(avg_score, 1),
        "rating_scale": RATING_SCALE,
    })


# ============================================================================
# AUDIT FORM
# ============================================================================

@app.get("/audit/new", response_class=HTMLResponse)
async def new_audit_form(request: Request):
    """Display new audit form."""
    return templates.TemplateResponse("audit_form.html", {
        "request": request,
        "audit": None,
        "rating_scale": RATING_SCALE,
        "warehouse_areas": WAREHOUSE_AREAS,
        "audit_tasks": AUDIT_TASKS,
        "today": date.today().isoformat(),
    })


@app.post("/audit/new")
async def create_audit(
    request: Request,
    db: Session = Depends(get_db),
    auditor_name: str = Form(...),
    dc_number: int = Form(6062),
    audit_date: str = Form(...),
    warehouse_area: str = Form(""),
    location: str = Form(""),
    spot_clean_rating: int = Form(1),
    spot_clean_comments: str = Form(""),
    sanitize_rating: int = Form(1),
    sanitize_comments: str = Form(""),
    refill_rating: int = Form(1),
    refill_comments: str = Form(""),
    polish_rating: int = Form(1),
    polish_comments: str = Form(""),
    mop_rating: int = Form(1),
    mop_comments: str = Form(""),
    damages_rating: int = Form(1),
    damages_comments: str = Form(""),
):
    """Create a new audit record."""
    audit = Audit(
        auditor_name=auditor_name,
        dc_number=dc_number,
        audit_date=datetime.strptime(audit_date, "%Y-%m-%d").date(),
        warehouse_area=warehouse_area or None,
        location=location or None,
        spot_clean_rating=spot_clean_rating,
        spot_clean_comments=spot_clean_comments or None,
        sanitize_rating=sanitize_rating,
        sanitize_comments=sanitize_comments or None,
        refill_rating=refill_rating,
        refill_comments=refill_comments or None,
        polish_rating=polish_rating,
        polish_comments=polish_comments or None,
        mop_rating=mop_rating,
        mop_comments=mop_comments or None,
        damages_rating=damages_rating,
        damages_comments=damages_comments or None,
    )
    
    db.add(audit)
    db.commit()
    db.refresh(audit)
    
    return RedirectResponse(url=f"/audit/{audit.id}", status_code=303)


# ============================================================================
# VIEW AUDIT
# ============================================================================

@app.get("/audit/{audit_id}", response_class=HTMLResponse)
async def view_audit(request: Request, audit_id: int, db: Session = Depends(get_db)):
    """View a single audit record."""
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    
    if not audit:
        return templates.TemplateResponse("404.html", {
            "request": request,
            "message": "Audit not found",
        }, status_code=404)
    
    return templates.TemplateResponse("audit_detail.html", {
        "request": request,
        "audit": audit,
        "rating_scale": RATING_SCALE,
        "audit_tasks": AUDIT_TASKS,
    })


# ============================================================================
# AUDIT LIST / HISTORY
# ============================================================================

@app.get("/audits", response_class=HTMLResponse)
async def audit_list(
    request: Request,
    db: Session = Depends(get_db),
    auditor: Optional[str] = Query(None),
    area: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
):
    """List all audits with filtering."""
    query = db.query(Audit)
    
    # Apply filters
    if auditor:
        query = query.filter(Audit.auditor_name.ilike(f"%{auditor}%"))
    if area:
        query = query.filter(Audit.warehouse_area == area)
    if date_from:
        query = query.filter(Audit.audit_date >= datetime.strptime(date_from, "%Y-%m-%d").date())
    if date_to:
        query = query.filter(Audit.audit_date <= datetime.strptime(date_to, "%Y-%m-%d").date())
    
    audits = query.order_by(desc(Audit.audit_date), desc(Audit.created_at)).all()
    
    # Get unique auditors for filter dropdown
    auditors = db.query(Audit.auditor_name).distinct().all()
    auditors = [a[0] for a in auditors]
    
    return templates.TemplateResponse("audit_list.html", {
        "request": request,
        "audits": audits,
        "auditors": auditors,
        "warehouse_areas": WAREHOUSE_AREAS,
        "rating_scale": RATING_SCALE,
        "filters": {
            "auditor": auditor or "",
            "area": area or "",
            "date_from": date_from or "",
            "date_to": date_to or "",
        },
    })


# ============================================================================
# DELETE AUDIT
# ============================================================================

@app.delete("/audit/{audit_id}")
async def delete_audit(audit_id: int, db: Session = Depends(get_db)):
    """Delete an audit record."""
    audit = db.query(Audit).filter(Audit.id == audit_id).first()
    if audit:
        db.delete(audit)
        db.commit()
    return {"success": True}


# ============================================================================
# API ENDPOINTS (for HTMX)
# ============================================================================

@app.get("/api/rating-badge/{rating}", response_class=HTMLResponse)
async def rating_badge(request: Request, rating: int):
    """Return HTML badge for a rating."""
    info = RATING_SCALE.get(rating, RATING_SCALE[1])
    color_classes = {
        "green": "bg-green-100 text-green-800 border-green-200",
        "blue": "bg-blue-100 text-blue-800 border-blue-200",
        "yellow": "bg-yellow-100 text-yellow-800 border-yellow-200",
        "orange": "bg-orange-100 text-orange-800 border-orange-200",
        "red": "bg-red-100 text-red-800 border-red-200",
    }
    color = color_classes.get(info["color"], color_classes["blue"])
    
    return f'<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border {color}">{rating} - {info["label"]}</span>'


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
