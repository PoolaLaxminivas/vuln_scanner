from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..dependencies import get_current_user, RoleChecker
from ..database import get_db

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(get_current_user)):
    return current_user

@router.get("/", response_model=List[schemas.UserResponse])
def list_users(db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    return db.query(models.User).all()

class RoleUpdateRequest(schemas.BaseModel):
    role: models.UserRole

@router.patch("/{user_id}/role", response_model=schemas.UserResponse)
def update_role(user_id: int, req: RoleUpdateRequest, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    user.role = req.role
    
    audit_log = models.AuditLog(
        user_id=current_user.id,
        action="UPDATE_ROLE",
        resource=f"User:{user.username}",
        details=f"Role changed to {req.role.value}"
    )
    db.add(audit_log)
    db.commit()
    db.refresh(user)
    return user

@router.patch("/{user_id}/deactivate", response_model=schemas.UserResponse)
def deactivate_user(user_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    user.is_active = False
    db.query(models.UserSession).filter(models.UserSession.user_id == user.id).update({"is_active": False})
    
    audit_log = models.AuditLog(
        user_id=current_user.id,
        action="DEACTIVATE_USER",
        resource=f"User:{user.username}"
    )
    db.add(audit_log)
    db.commit()
    db.refresh(user)
    return user

@router.get("/audit-logs", response_model=List[schemas.AuditLogResponse])
def get_audit_logs(skip: int = 0, limit: int = 50, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "auditor"]))):
    return db.query(models.AuditLog).order_by(models.AuditLog.created_at.desc()).offset(skip).limit(limit).all()
