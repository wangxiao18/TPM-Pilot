"""Core data models shared across all services"""
import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, ForeignKey, JSON,
    Float, Text, Date, Enum as SAEnum,
)
from sqlalchemy.orm import relationship
import enum

from app.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class Tenant(Base):
    """Multi-tenant: one tenant = one factory"""
    __tablename__ = "tenants"

    id = Column(String, primary_key=True, default=_uuid)
    name = Column(String(255), nullable=False)
    code = Column(String(64), unique=True, nullable=False)
    factory_type = Column(String(64))
    country = Column(String(8), default="CN")
    timezone = Column(String(32), default="Asia/Shanghai")
    config = Column(JSON, default=dict)
    llm_config = Column(JSON, default=dict)
    branding = Column(JSON, default=dict)  # logo, theme_color, product_name
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")


    users = relationship("User", back_populates="tenant")


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    username = Column(String(128), nullable=False)
    password_hash = Column(String(255), nullable=False)
    display_name = Column(String(128))
    email = Column(String(255))
    role = Column(String(32), default="tpm_operator")
    department = Column(String(64))
    avatar_url = Column(String(512))
    is_active = Column(Boolean, default=True)
    last_login_at = Column(DateTime)
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()")

    tenant = relationship("Tenant", back_populates="users")


class FactoryCalendar(Base):
    __tablename__ = "factory_calendars"

    id = Column(String, primary_key=True, default=_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    date = Column(String(10), nullable=False)  # YYYY-MM-DD
    day_type = Column(String(16), nullable=False)  # workday / holiday / overtime
    shift = Column(String(16), default="day")  # day / night / full
    note = Column(String(255))


class PluginInstance(Base):
    __tablename__ = "plugin_instances"

    id = Column(String, primary_key=True, default=_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    plugin_id = Column(String(64), nullable=False)
    version = Column(String(16))
    config = Column(JSON, default=dict)
    is_enabled = Column(Boolean, default=True)
    installed_at = Column(DateTime, server_default="now()")


# ── Project Management ──

class Schedule(Base):
    """排程方案"""
    __tablename__ = "schedules"

    id = Column(String, primary_key=True, default=_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    created_by = Column(String, ForeignKey("users.id"))
    name = Column(String(255), nullable=False)
    project_type = Column(String(32), nullable=False)  # npi_import / ecn_change
    product_line = Column(String(64))  # ThinkPad / ThinkBook / ThinkStation / ThinkSmart
    product_model = Column(String(64))  # X1 Carbon G15
    deadline = Column(String(10), nullable=False)
    standard_lt_weeks = Column(Integer, default=78)  # 78周标准生命周期
    constraints = Column(JSON, default=dict)
    status = Column(String(16), default="draft")  # draft / active / archived
    version = Column(Integer, default=1)
    gantt_config = Column(JSON, default=dict)  # 甘特图展示配置
    notes = Column(Text)
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")


    tasks = relationship("ScheduleTask", back_populates="schedule", cascade="all, delete-orphan")


class ScheduleTask(Base):
    """排程任务节点"""
    __tablename__ = "schedule_tasks"

    id = Column(String, primary_key=True, default=_uuid)
    schedule_id = Column(String, ForeignKey("schedules.id"), nullable=False, index=True)
    task_index = Column(Integer)
    name = Column(String(255), nullable=False)
    phase = Column(String(64))
    start_date = Column(String(10))
    end_date = Column(String(10))
    duration_days = Column(Integer)
    dependencies = Column(JSON, default=list)
    assignees = Column(JSON, default=list)  # ["@TPM", "@ME", "@EE"]
    resource = Column(String(128))
    is_critical = Column(Boolean, default=False)
    is_milestone = Column(Boolean, default=False)
    ai_generated = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, server_default="now()")

    schedule = relationship("Schedule", back_populates="tasks")


class ScheduleVersion(Base):
    """排程版本记录（用于对比）"""
    __tablename__ = "schedule_versions"

    id = Column(String, primary_key=True, default=_uuid)
    schedule_id = Column(String, ForeignKey("schedules.id"), nullable=False, index=True)
    version = Column(Integer, nullable=False)
    snapshot = Column(JSON, nullable=False)  # 完整快照
    change_summary = Column(Text)
    created_by = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default="now()")


# ── Design Engineering ──

class DesignRisk(Base):
    """设计风险"""
    __tablename__ = "design_risks"

    id = Column(String, primary_key=True, default=_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    schedule_id = Column(String, ForeignKey("schedules.id"))
    product_line = Column(String(64))
    product_model = Column(String(64))
    risk_type = Column(String(32))  # structural / thermal / reliability / emc / cosmetic
    title = Column(String(255), nullable=False)
    description = Column(Text)
    severity = Column(String(16), default="medium")  # high / medium / low
    probability = Column(String(16), default="medium")
    impact = Column(Text)
    suggested_actions = Column(JSON, default=list)
    based_on_history = Column(JSON, default=list)  # 参考的历史风险
    status = Column(String(16), default="open")  # open / mitigating / closed
    assignees = Column(JSON, default=list)
    created_by = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")



class DesignSolution(Base):
    """设计方案"""
    __tablename__ = "design_solutions"

    id = Column(String, primary_key=True, default=_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    schedule_id = Column(String, ForeignKey("schedules.id"))
    product_line = Column(String(64))
    product_model = Column(String(64))
    platform = Column(String(64))  # Intel PTL etc.
    title = Column(String(255), nullable=False)
    description = Column(Text)
    architecture = Column(JSON, default=dict)
    risks = Column(JSON, default=list)
    based_on_history = Column(JSON, default=list)
    customer_feedback = Column(JSON, default=list)
    status = Column(String(16), default="draft")
    created_by = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")



# ── Defect Solutions ──

class Defect(Base):
    """缺陷"""
    __tablename__ = "defects"

    id = Column(String, primary_key=True, default=_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    schedule_id = Column(String, ForeignKey("schedules.id"))
    product_line = Column(String(64))
    product_model = Column(String(64))
    title = Column(String(255), nullable=False)
    found_in_phase = Column(String(16))  # SIT / DVT / PVT
    environment = Column(String(128))
    description = Column(Text)
    reproduction = Column(Text)
    severity = Column(String(16), default="medium")
    priority = Column(String(16), default="medium")
    status = Column(String(16), default="open")
    assignees = Column(JSON, default=list)
    created_by = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")



class DefectAnalysis(Base):
    """AI缺陷分析"""
    __tablename__ = "defect_analyses"

    id = Column(String, primary_key=True, default=_uuid)
    defect_id = Column(String, ForeignKey("defects.id"), nullable=False, index=True)
    matched_history = Column(JSON, default=list)
    root_causes = Column(JSON, default=list)
    solutions = Column(JSON, default=list)
    verification_plan = Column(JSON, default=dict)
    confidence = Column(Float, default=0.0)
    created_at = Column(DateTime, server_default="now()")


# ── Resource Dashboard ──

class Resource(Base):
    """资源"""
    __tablename__ = "resources"

    id = Column(String, primary_key=True, default=_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    resource_type = Column(String(32))  # lab / equipment / chamber / personnel
    location = Column(String(128))
    capacity = Column(Integer, default=1)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default="now()")


class ResourceBooking(Base):
    """资源预约"""
    __tablename__ = "resource_bookings"

    id = Column(String, primary_key=True, default=_uuid)
    resource_id = Column(String, ForeignKey("resources.id"), nullable=False, index=True)
    schedule_id = Column(String, ForeignKey("schedules.id"))
    project_name = Column(String(255))
    start_date = Column(String(10), nullable=False)
    end_date = Column(String(10), nullable=False)
    utilization_percent = Column(Float, default=0.0)
    status = Column(String(16), default="confirmed")  # confirmed / tentative / cancelled
    notes = Column(Text)
    created_by = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, server_default="now()")


# ── Knowledge Base ──

class KnowledgeBase(Base):
    __tablename__ = "knowledge_bases"

    id = Column(String, primary_key=True, default=_uuid)
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    kb_type = Column(String(32))  # sop / template / history / equipment / defect
    description = Column(Text)
    document_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default="now()")
    updated_at = Column(DateTime, server_default="now()", onupdate="now()")



class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=_uuid)
    kb_id = Column(String, ForeignKey("knowledge_bases.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(16))  # pdf / docx / xlsx / md
    file_path = Column(String(512))
    file_size = Column(Integer)
    chunk_count = Column(Integer, default=0)
    doc_metadata = Column(JSON, default=dict)
    uploaded_by = Column(String, ForeignKey("users.id"))
    uploaded_at = Column(DateTime, server_default="now()")
