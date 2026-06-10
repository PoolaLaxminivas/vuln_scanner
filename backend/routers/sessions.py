from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Any
from .. import models, schemas
from ..dependencies import get_current_user
from ..database import get_db

router = APIRouter(prefix="/sessions", tags=["sessions"])

@router.get("/", response_model=List[Any])
def get_my_sessions(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    sessions = db.query(models.UserSession).filter(
        models.UserSession.user_id == current_user.id,
        models.UserSession.is_active == True
    ).all()
    return [{"id": s.id, "ip_address": s.ip_address, "user_agent": s.user_agent, "created_at": s.created_at, "expires_at": s.expires_at} for s in sessions]

@router.delete("/{session_id}")
def revoke_session(session_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    session = db.query(models.UserSession).filter(
        models.UserSession.id == session_id,
        models.UserSession.user_id == current_user.id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    session.is_active = False
    db.commit()
    return {"message": "Session revoked"}

@router.delete("/all/revoke")
def revoke_all_sessions(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db.query(models.UserSession).filter(
        models.UserSession.user_id == current_user.id,
        models.UserSession.is_active == True
    ).update({"is_active": False})
    
    db.commit()
    return {"message": "All sessions revoked"}
