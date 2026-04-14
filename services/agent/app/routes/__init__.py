"""Agent service API routes"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel
from typing import Optional
import httpx

from app.agents.orchestrator import AgentOrchestrator
from app.dependencies import get_current_user, get_current_tenant, require_role
from app.models import (
    Schedule, ScheduleTask, DesignRisk, DesignSolution,
    Defect, DefectAnalysis, User, Tenant,
)
from app.database import get_db
from app.config import get_settings
settings = get_settings()

agent_routes = APIRouter()
design_routes = APIRouter()
defect_routes = APIRouter()


# ── Schemas ──

class GenerateScheduleRequest(BaseModel):
    project_type: str  # npi_import / ecn_change
    product_line: str  # ThinkPad / ThinkBook / ThinkStation / ThinkSmart
    product_model: str = ""
    deadline: str  # YYYY-MM-DD
    constraints: Optional[dict] = None
    kb_query: Optional[str] = None


class DesignRiskRequest(BaseModel):
    design_description: str
    product_line: str = ""
    product_model: str = ""
    risk_types: Optional[list[str]] = None


class DefectAnalysisRequest(BaseModel):
    title: str
    description: str
    environment: str = ""
    found_in_phase: str = ""
    severity: str = "medium"
    product_line: str = ""
    product_model: str = ""


# ── Agent Routes ──

@agent_routes.post("/generate-schedule")
async def generate_schedule(
    req: GenerateScheduleRequest,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    """AI generates a complete schedule with task decomposition and backward scheduling"""
    # Optionally search knowledge base
    kb_results = None
    if req.kb_query:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    f"{settings.knowledge_service_url}/api/v1/search",
                    json={
                        "tenant_id": tenant.id,
                        "query": req.kb_query,
                        "top_k": 5,
                    },
                )
                if resp.status_code == 200:
                    kb_results = resp.json().get("results", [])
        except Exception:
            pass  # Knowledge base is optional

    try:
        orchestrator = AgentOrchestrator(tenant.id)
        result = await orchestrator.generate_schedule(
            project_type=req.project_type,
            product_line=req.product_line,
            product_model=req.product_model,
            deadline=req.deadline,
            constraints=req.constraints,
            kb_results=kb_results,
        )
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Schedule generation failed: {e}")
        return {"error": str(e), "tasks": [], "needs_manual_review": True}

    return result


@agent_routes.post("/chat")
async def chat(
    message: str,
    context: Optional[dict] = None,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    """General AI chat endpoint"""
    from app.agents.orchestrator import AgentOrchestrator
    orchestrator = AgentOrchestrator(tenant.id)
    system = f"""你是联想NPI团队的AI助手。你精通ThinkPad/ThinkBook/ThinkStation/ThinkSmart产品的NPI流程。
当前用户: {user.display_name or user.username}
租户: {tenant.name}"""

    result = await orchestrator.llm.chat(system=system, user=message)
    return {"response": result}


# ── Design Engineering Routes ──

@design_routes.post("/analyze-risk")
async def analyze_design_risk(
    req: DesignRiskRequest,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    """AI analyzes design risks"""
    orchestrator = AgentOrchestrator(tenant.id)
    result = await orchestrator.analyze_design_risk(
        design_description=req.design_description,
        product_line=req.product_line,
        product_model=req.product_model,
        risk_types=req.risk_types,
    )

    # Save to database
    for risk in result.get("risks", []):
        db.add(DesignRisk(
            tenant_id=tenant.id,
            product_line=req.product_line,
            product_model=req.product_model,
            risk_type=risk.get("risk_type", ""),
            title=risk.get("title", ""),
            description=risk.get("description", ""),
            severity=risk.get("severity", "medium"),
            impact=risk.get("impact", ""),
            suggested_actions=risk.get("suggested_actions", []),
            based_on_history=risk.get("based_on_history", []),
            created_by=user.id,
        ))
    await db.commit()

    return result


@design_routes.get("/risks/")
async def list_risks(
    schedule_id: Optional[str] = None,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    """List design risks"""
    from sqlalchemy import select
    query = select(DesignRisk).where(DesignRisk.tenant_id == tenant.id)
    if schedule_id:
        query = query.where(DesignRisk.schedule_id == schedule_id)
    result = await db.execute(query.order_by(DesignRisk.created_at.desc()))
    return result.scalars().all()


# ── Defect Solutions Routes ──

@defect_routes.post("/analyze")
async def analyze_defect(
    req: DefectAnalysisRequest,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    """AI analyzes a defect - matches history, finds root causes, suggests solutions"""
    # Create defect record
    defect = Defect(
        tenant_id=tenant.id,
        product_line=req.product_line,
        product_model=req.product_model,
        title=req.title,
        description=req.description,
        environment=req.environment,
        found_in_phase=req.found_in_phase,
        severity=req.severity,
        status="investigating",
        created_by=user.id,
    )
    db.add(defect)
    await db.flush()

    # Search knowledge base for similar defects
    kb_results = None
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{settings.knowledge_service_url}/api/v1/search",
                json={
                    "tenant_id": tenant.id,
                    "query": f"缺陷 {req.title} {req.description[:100]}",
                    "kb_type": "defect",
                    "top_k": 5,
                },
            )
            if resp.status_code == 200:
                kb_results = resp.json().get("results", [])
    except Exception:
        pass

    # Run AI analysis
    orchestrator = AgentOrchestrator(tenant.id)
    analysis = await orchestrator.analyze_defect(
        defect_description=req.description,
        environment=req.environment,
        product_line=req.product_line,
        product_model=req.product_model,
        kb_results=kb_results,
    )

    # Save analysis
    db.add(DefectAnalysis(
        defect_id=defect.id,
        matched_history=analysis.get("matched_history", []),
        root_causes=analysis.get("root_causes", []),
        solutions=analysis.get("solutions", []),
    ))
    await db.commit()

    return {
        "defect_id": defect.id,
        **analysis,
    }


@defect_routes.get("/")
async def list_defects(
    status: Optional[str] = None,
    db=Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: Tenant = Depends(get_current_tenant),
):
    """List defects"""
    from sqlalchemy import select
    query = select(Defect).where(Defect.tenant_id == tenant.id)
    if status:
        query = query.where(Defect.status == status)
    result = await db.execute(query.order_by(Defect.created_at.desc()))
    return result.scalars().all()
