"""Admin endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query

from app.routes.auth import get_current_user
from app.schemas.admin import AuditLogListResponse, UserListResponse, SystemStatus

router = APIRouter()


async def require_admin(user=Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Acesso restrito a administradores")
    return user


@router.get("/users", response_model=UserListResponse)
async def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    admin=Depends(require_admin),
):
    from app.services.database import list_users

    return await list_users(page=page, per_page=per_page)


@router.get("/audit", response_model=AuditLogListResponse)
async def list_audit_logs(
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    user_id: int | None = None,
    action: str | None = None,
    admin=Depends(require_admin),
):
    from app.services.database import list_audit_logs

    return await list_audit_logs(
        page=page, per_page=per_page, user_id=user_id, action=action
    )


@router.get("/status", response_model=SystemStatus)
async def system_status(admin=Depends(require_admin)):
    from app.services.monitoring import get_system_status

    return await get_system_status()
