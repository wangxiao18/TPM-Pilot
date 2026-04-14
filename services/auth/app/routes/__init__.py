"""Auth service API routes"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
import bcrypt

from app.database import get_db
from app.models import User, Tenant
from app.jwt_handler import create_access_token
from app.dependencies import get_current_user, require_role


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(12)).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


# ── Schemas ──

class LoginRequest(BaseModel):
    username: str
    password: str
    tenant_code: str | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


class CreateUserRequest(BaseModel):
    username: str
    password: str
    display_name: str | None = None
    email: str | None = None
    role: str = "tpm_operator"


class CreateTenantRequest(BaseModel):
    code: str
    name: str
    factory_type: str = "laptop_assembly"
    country: str = "CN"
    timezone: str = "Asia/Shanghai"


class UpdateUserRequest(BaseModel):
    display_name: str | None = None
    email: str | None = None
    role: str | None = None
    department: str | None = None
    is_active: bool | None = None


# ── Auth Routes ──

auth_routes = APIRouter()


@auth_routes.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    query = select(User).where(User.username == req.username)
    if req.tenant_code:
        query = query.join(Tenant).where(Tenant.code == req.tenant_code)
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")

    # Update last login
    from datetime import datetime
    user.last_login_at = datetime.utcnow()
    await db.commit()

    token = create_access_token(user.id, user.tenant_id, user.role)
    return TokenResponse(
        access_token=token,
        user={
            "id": user.id,
            "username": user.username,
            "display_name": user.display_name,
            "role": user.role,
            "tenant_id": user.tenant_id,
        },
    )


@auth_routes.get("/me")
async def get_me(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "username": user.username,
        "display_name": user.display_name,
        "email": user.email,
        "role": user.role,
        "department": user.department,
        "tenant_id": user.tenant_id,
    }


# ── Tenant Routes ──

tenant_routes = APIRouter()


@tenant_routes.post("/")
async def create_tenant(req: CreateTenantRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Tenant).where(Tenant.code == req.code))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Tenant code already exists")

    tenant = Tenant(
        code=req.code,
        name=req.name,
        factory_type=req.factory_type,
        country=req.country,
        timezone=req.timezone,
    )
    db.add(tenant)
    await db.commit()
    await db.refresh(tenant)
    return {"id": tenant.id, "code": tenant.code, "name": tenant.name}


@tenant_routes.get("/")
async def list_tenants(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Tenant).where(Tenant.is_active == True))
    return result.scalars().all()


@tenant_routes.get("/{tenant_code}")
async def get_tenant(tenant_code: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Tenant).where(Tenant.code == tenant_code))
    tenant = result.scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return tenant


# ── User Routes ──

user_routes = APIRouter()


@user_routes.post("/")
async def create_user(
    req: CreateUserRequest,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_role("admin")),
):
    user = User(
        username=req.username,
        password_hash=hash_password(req.password),
        display_name=req.display_name or req.username,
        email=req.email,
        role=req.role,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return {"id": user.id, "username": user.username, "role": user.role}


@user_routes.get("/")
async def list_users(
    tenant_id: str | None = None,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_role("admin", "tpm_manager")),
):
    query = select(User)
    if tenant_id:
        query = query.where(User.tenant_id == tenant_id)
    result = await db.execute(query)
    return result.scalars().all()


@user_routes.get("/{user_id}")
async def get_user(user_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@user_routes.put("/{user_id}")
async def update_user(
    user_id: str,
    req: UpdateUserRequest,
    db: AsyncSession = Depends(get_db),
    _current: User = Depends(require_role("admin")),
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    update_data = req.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    await db.commit()
    return {"id": user.id, "updated": True}
