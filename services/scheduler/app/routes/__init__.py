"""Scheduler service API routes"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional

from app.engine.backward import BackwardScheduler
from app.engine.critical_path import analyze_critical_path
from app.renderer.plotly_gantt import generate_gantt_html, generate_gantt_json
from app.renderer.excel_export import export_schedule_to_excel
from app.renderer.pptx_export import export_schedule_to_pptx
from app.dependencies import get_current_user, get_current_tenant, require_role
from app.models import Schedule, ScheduleTask, ScheduleVersion, User, Tenant
from app.database import get_db
import io

scheduler_engine = BackwardScheduler()

# ── Schemas ──

class TaskInput(BaseModel):
    id: str
    name: str
    phase: str = ""
    duration_days: int = 1
    dependencies: list[str] = []
    assignees: list[str] = []
    resource: str = ""
    notes: str = ""


class CreateScheduleRequest(BaseModel):
    name: str
    project_type: str  # npi_import / ecn_change
    product_line: str = ""
    product_model: str = ""
    deadline: str  # YYYY-MM-DD
    standard_lt_weeks: int = 78
    tasks: list[TaskInput]
    constraints: Optional[dict] = None
    notes: str = ""


class UpdateScheduleRequest(BaseModel):
    name: Optional[str] = None
    deadline: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None


# ── Schedule Routes ──

schedule_routes = APIRouter()


@schedule_routes.post("/")
async def create_schedule(
    req: CreateScheduleRequest,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    """Create a new schedule with AI-powered backward scheduling"""
    tasks_data = [t.model_dump() for t in req.tasks]

    try:
        result = scheduler_engine.schedule(
            tasks=tasks_data,
            deadline=req.deadline,
            constraints=req.constraints,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Critical path analysis
    cp_analysis = analyze_critical_path(result["tasks"])

    # Save to database
    schedule = Schedule(
        tenant_id=tenant.id,
        created_by=user.id,
        name=req.name,
        project_type=req.project_type,
        product_line=req.product_line,
        product_model=req.product_model,
        deadline=req.deadline,
        standard_lt_weeks=req.standard_lt_weeks,
        constraints=req.constraints or {},
        status="draft",
    )
    db.add(schedule)
    await db.flush()

    for task_data in result["tasks"]:
        db.add(ScheduleTask(
            schedule_id=schedule.id,
            task_index=result["tasks"].index(task_data),
            **task_data,
        ))

    # Save initial version
    db.add(ScheduleVersion(
        schedule_id=schedule.id,
        version=1,
        snapshot=result,
        created_by=user.id,
    ))

    await db.commit()

    return {
        "id": schedule.id,
        **result,
        "critical_path": cp_analysis,
    }


@schedule_routes.get("/")
async def list_schedules(
    project_type: Optional[str] = None,
    status: Optional[str] = None,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    from sqlalchemy import select
    query = select(Schedule).where(Schedule.tenant_id == tenant.id)
    if project_type:
        query = query.where(Schedule.project_type == project_type)
    if status:
        query = query.where(Schedule.status == status)
    result = await db.execute(query.order_by(Schedule.created_at.desc()))
    schedules = result.scalars().all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "project_type": s.project_type,
            "product_line": s.product_line,
            "product_model": s.product_model,
            "deadline": s.deadline,
            "status": s.status,
            "version": s.version,
            "created_at": s.created_at.isoformat(),
        }
        for s in schedules
    ]


@schedule_routes.get("/{schedule_id}")
async def get_schedule(
    schedule_id: str,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
):
    from sqlalchemy import select
    result = await db.execute(
        select(Schedule).where(Schedule.id == schedule_id)
    )
    schedule = result.scalar_one_or_none()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    tasks_result = await db.execute(
        select(ScheduleTask).where(ScheduleTask.schedule_id == schedule_id).order_by(ScheduleTask.task_index)
    )
    tasks = tasks_result.scalars().all()

    return {
        "id": schedule.id,
        "name": schedule.name,
        "project_type": schedule.project_type,
        "product_line": schedule.product_line,
        "product_model": schedule.product_model,
        "deadline": schedule.deadline,
        "standard_lt_weeks": schedule.standard_lt_weeks,
        "constraints": schedule.constraints,
        "status": schedule.status,
        "version": schedule.version,
        "tasks": [
            {
                "id": t.id,
                "task_index": t.task_index,
                "name": t.name,
                "phase": t.phase,
                "start_date": t.start_date,
                "end_date": t.end_date,
                "duration_days": t.duration_days,
                "dependencies": t.dependencies,
                "assignees": t.assignees,
                "resource": t.resource,
                "is_critical": t.is_critical,
                "is_milestone": t.is_milestone,
                "notes": t.notes,
            }
            for t in tasks
        ],
    }


@schedule_routes.get("/{schedule_id}/gantt")
async def get_gantt_chart(schedule_id: str, db=Depends(get_db), user=Depends(get_current_user)):
    """Get interactive Gantt chart HTML for a schedule"""
    from sqlalchemy import select
    result = await db.execute(select(Schedule).where(Schedule.id == schedule_id))
    schedule = result.scalar_one_or_none()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    tasks_result = await db.execute(
        select(ScheduleTask).where(ScheduleTask.schedule_id == schedule_id).order_by(ScheduleTask.task_index)
    )
    tasks = tasks_result.scalars().all()

    schedule_data = {
        "deadline": schedule.deadline,
        "product_line": schedule.product_line,
        "tasks": [
            {
                "id": t.id,
                "name": t.name,
                "phase": t.phase,
                "start_date": t.start_date,
                "end_date": t.end_date,
                "duration_days": t.duration_days,
                "dependencies": t.dependencies,
                "assignees": t.assignees,
                "resource": t.resource,
                "is_critical": t.is_critical,
                "is_milestone": t.is_milestone,
            }
            for t in tasks
        ],
    }

    total_days = 0
    if tasks:
        starts = [t.start_date for t in tasks if t.start_date]
        if starts:
            from datetime import date
            earliest = min(date.fromisoformat(s) for s in starts)
            total_days = (date.fromisoformat(schedule.deadline) - earliest).days
    schedule_data["total_days"] = total_days

    return {
        "html": generate_gantt_html(schedule_data),
        "data": generate_gantt_json(schedule_data),
    }


# ── Export Routes ──

export_routes = APIRouter()


@export_routes.get("/excel/{schedule_id}")
async def export_excel(schedule_id: str, db=Depends(get_db), user=Depends(get_current_user)):
    """Export schedule as Excel file"""
    schedule = await _get_schedule_with_tasks(db, schedule_id)
    buf = io.BytesIO()
    export_schedule_to_excel(schedule, buf)
    buf.seek(0)
    from fastapi.responses import StreamingResponse
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={schedule['name']}.xlsx"},
    )


@export_routes.get("/pptx/{schedule_id}")
async def export_pptx(schedule_id: str, db=Depends(get_db), user=Depends(get_current_user)):
    """Export schedule as PowerPoint file"""
    schedule = await _get_schedule_with_tasks(db, schedule_id)
    buf = io.BytesIO()
    export_schedule_to_pptx(schedule, buf)
    buf.seek(0)
    from fastapi.responses import StreamingResponse
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f"attachment; filename={schedule['name']}.pptx"},
    )


# ── Calendar Routes ──

calendar_routes = APIRouter()


@calendar_routes.get("/")
async def get_calendar(
    year: int,
    db=Depends(get_db),
    tenant: Tenant = Depends(get_current_tenant),
):
    """Get factory calendar for a year"""
    from sqlalchemy import select
    result = await db.execute(
        select(FactoryCalendar).where(
            FactoryCalendar.tenant_id == tenant.id,
            FactoryCalendar.date.startswith(str(year)),
        ).order_by(FactoryCalendar.date)
    )
    return result.scalars().all()


# ── Helpers ──

async def _get_schedule_with_tasks(db, schedule_id: str) -> dict:
    from sqlalchemy import select
    result = await db.execute(select(Schedule).where(Schedule.id == schedule_id))
    schedule = result.scalar_one_or_none()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")

    tasks_result = await db.execute(
        select(ScheduleTask).where(ScheduleTask.schedule_id == schedule_id).order_by(ScheduleTask.task_index)
    )
    tasks = tasks_result.scalars().all()

    return {
        "name": schedule.name,
        "product_line": schedule.product_line,
        "deadline": schedule.deadline,
        "total_days": 0,
        "tasks": [
            {
                "name": t.name,
                "phase": t.phase,
                "start_date": t.start_date,
                "end_date": t.end_date,
                "duration_days": t.duration_days,
                "dependencies": t.dependencies,
                "assignees": t.assignees,
                "resource": t.resource,
                "is_critical": t.is_critical,
                "is_milestone": t.is_milestone,
                "notes": t.notes,
            }
            for t in tasks
        ],
    }
