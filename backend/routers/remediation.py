from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict
from datetime import datetime
from .. import models, schemas
from ..dependencies import get_current_user, RoleChecker
from ..database import get_db

router = APIRouter(prefix="/remediation", tags=["remediation"])

@router.post("/assign")
def assign_task(req: schemas.RemediationTaskCreate, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "security_analyst", "soc_engineer"]))):
    vuln = db.query(models.Vulnerability).filter(models.Vulnerability.id == req.vulnerability_id).first()
    if not vuln:
        raise HTTPException(status_code=404, detail="Vulnerability not found")
        
    task = db.query(models.RemediationTask).filter(models.RemediationTask.vulnerability_id == req.vulnerability_id).first()
    if task:
        raise HTTPException(status_code=400, detail="Task already exists for this vulnerability")
        
    task = models.RemediationTask(**req.model_dump())
    db.add(task)
    
    vuln.status = models.VulnStatus.in_progress
    
    audit_log = models.AuditLog(
        user_id=current_user.id,
        action="ASSIGN_REMEDIATION",
        resource=f"Vulnerability:{vuln.id}",
        details=f"Assigned to {req.assigned_to}"
    )
    db.add(audit_log)
    db.commit()
    return {"message": "Remediation task created"}

@router.get("/tasks")
def get_tasks(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.RemediationTask).all()

@router.patch("/tasks/{id}/status")
def update_task_status(id: int, status: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    task = db.query(models.RemediationTask).filter(models.RemediationTask.id == id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
        
    task.status = status
    if status == "resolved":
        task.resolved_at = datetime.utcnow()
        task.vulnerability.status = models.VulnStatus.resolved
    else:
        task.resolved_at = None
        
    db.commit()
    return {"message": "Status updated"}

@router.get("/stats")
def get_remediation_stats(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    total = db.query(func.count(models.RemediationTask.id)).scalar()
    open_tasks = db.query(func.count(models.RemediationTask.id)).filter(models.RemediationTask.status == "open").scalar()
    in_progress = db.query(func.count(models.RemediationTask.id)).filter(models.RemediationTask.status == "in_progress").scalar()
    resolved = db.query(func.count(models.RemediationTask.id)).filter(models.RemediationTask.status == "resolved").scalar()
    overdue = db.query(func.count(models.RemediationTask.id)).filter(
        models.RemediationTask.sla_deadline < datetime.utcnow(),
        models.RemediationTask.status != "resolved"
    ).scalar()
    
    return {
        "total": total,
        "open": open_tasks,
        "in_progress": in_progress,
        "resolved": resolved,
        "overdue": overdue
    }
