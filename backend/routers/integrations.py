from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..dependencies import get_current_user, RoleChecker
from ..database import get_db
import json
from cryptography.fernet import Fernet
import os

router = APIRouter(prefix="/integrations", tags=["integrations"])

# Must use 32 url-safe base64-encoded bytes
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", "bXktdmFsaWQtMzItYnl0ZS1mZXJuZXQta2V5LWhlcmU9").encode()
cipher_suite = Fernet(ENCRYPTION_KEY)

@router.post("/")
def create_integration(req: schemas.IntegrationCreate, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    encrypted_config = cipher_suite.encrypt(req.config.encode()).decode()
    
    integration = models.Integration(
        name=req.name,
        config=encrypted_config,
        is_active=req.is_active
    )
    db.add(integration)
    db.commit()
    return {"message": "Integration configured"}

@router.get("/")
def list_integrations(db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    integrations = db.query(models.Integration).all()
    res = []
    for i in integrations:
        res.append({"id": i.id, "name": i.name, "is_active": i.is_active})
    return res

@router.post("/jira/ticket")
def create_jira_ticket(vulnerability_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "security_analyst"]))):
    # Mock creating jira ticket
    return {"ticket_id": "VULN-123", "ticket_url": "https://jira.company.com/browse/VULN-123"}

@router.delete("/{id}")
def delete_integration(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    i = db.query(models.Integration).filter(models.Integration.id == id).first()
    if not i:
        raise HTTPException(status_code=404, detail="Integration not found")
    db.delete(i)
    db.commit()
    return {"message": "Integration removed"}
