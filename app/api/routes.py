import uuid

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Report, Variety
from app.schemas.reports import ReportCreate, ReportCreated, VarietyOut
from app.services.report_composer import compose_report

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    varieties = list(db.scalars(select(Variety).order_by(Variety.name)).all())
    return templates.TemplateResponse("form.html", {"request": request, "varieties": varieties})


@router.post("/reports/form")
async def create_report_from_form(
    variety: str = Form(...),
    location: str = Form(...),
    planting_date: str = Form(...),
    field_size_ha: float | None = Form(None),
    irrigation_type: str | None = Form(None),
    seed_source: str | None = Form(None),
    previous_crop: str | None = Form(None),
    priority: str | None = Form(None),
    contact_email: str | None = Form(None),
    db: Session = Depends(get_db),
):
    request = ReportCreate(
        variety=variety,
        location=location,
        planting_date=planting_date,
        field_size_ha=field_size_ha,
        irrigation_type=irrigation_type or None,
        seed_source=seed_source or None,
        previous_crop=previous_crop or None,
        priority=priority or None,
        contact_email=contact_email or None,
    )
    created = await create_report(request, db)
    return RedirectResponse(created.report_url, status_code=status.HTTP_303_SEE_OTHER)


@router.post("/api/v1/reports", response_model=ReportCreated, status_code=status.HTTP_201_CREATED)
async def create_report(request: ReportCreate, db: Session = Depends(get_db)):
    report_id = uuid.uuid4()
    payload, weather, variety = await compose_report(db, str(report_id), request)
    report = Report(
        id=report_id,
        variety_id=variety.id if variety.id else None,
        location_raw=payload["inputs"]["location"]["raw"],
        latitude=payload["inputs"]["location"]["lat"],
        longitude=payload["inputs"]["location"]["lon"],
        planting_date=request.planting_date,
        field_size_ha=request.field_size_ha,
        irrigation_type=request.irrigation_type,
        seed_source=request.seed_source,
        previous_crop=request.previous_crop,
        priority=request.priority,
        contact_email=str(request.contact_email) if request.contact_email else None,
        report_payload=payload,
        weather_snapshot=weather,
    )
    db.add(report)
    db.commit()
    return ReportCreated(report_id=str(report.id), report_url=f"/api/v1/reports/{report.id}")


@router.get("/api/v1/reports/{report_id}.json")
async def get_report_json(report_id: uuid.UUID, db: Session = Depends(get_db)):
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report.report_payload


@router.get("/api/v1/reports/{report_id}", response_class=HTMLResponse)
async def get_report_html(report_id: uuid.UUID, request: Request, db: Session = Depends(get_db)):
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return templates.TemplateResponse("report.html", {"request": request, "report": report.report_payload})


@router.get("/api/v1/varieties", response_model=list[VarietyOut])
async def list_varieties(db: Session = Depends(get_db)):
    return list(db.scalars(select(Variety).order_by(Variety.name)).all())
