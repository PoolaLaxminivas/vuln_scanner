from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from .. import models, schemas, security
from ..dependencies import get_current_user, get_client_ip
from ..database import get_db
from ..middleware.rate_limit import limiter
from datetime import datetime, timedelta
import re

router = APIRouter(prefix="/auth", tags=["auth"])

def validate_password_policy(password: str):
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters")
    if not re.search(r"[A-Z]", password):
        raise ValueError("Password must contain at least one uppercase letter")
    if not re.search(r"[a-z]", password):
        raise ValueError("Password must contain at least one lowercase letter")
    if not re.search(r"\d", password):
        raise ValueError("Password must contain at least one digit")
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        raise ValueError("Password must contain at least one special character")

@router.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        validate_password_policy(user.password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    db_user = db.query(models.User).filter(
        (models.User.email == user.email) | (models.User.username == user.username)
    ).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email or username already registered")
        
    hashed_password = security.get_password_hash(user.password)
    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        role=user.role
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

class LoginRequest(schemas.BaseModel):
    username: str
    password: str
    totp_code: str | None = None

@router.post("/login")
@limiter.limit("5/minute")
def login(request: Request, login_req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == login_req.username).first()
    if not user or not security.verify_password(login_req.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
        
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")

    if user.mfa_enabled:
        if not login_req.totp_code:
            return {"mfa_required": True, "message": "MFA required"}
        if not security.verify_totp(user.mfa_secret, login_req.totp_code):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid MFA code")

    access_token = security.create_access_token(data={"sub": user.username, "role": user.role.value})
    
    ip_address = get_client_ip(request)
    user_agent = request.headers.get('user-agent')
    token_hash = security.get_password_hash(access_token)
    expires_at = datetime.utcnow() + timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    db_session = models.UserSession(
        user_id=user.id,
        token_hash=token_hash,
        ip_address=ip_address,
        user_agent=user_agent,
        expires_at=expires_at
    )
    
    audit_log = models.AuditLog(
        user_id=user.id,
        action="LOGIN",
        ip_address=ip_address,
        details="User logged in"
    )
    
    user.last_login = datetime.utcnow()
    db.add(db_session)
    db.add(audit_log)
    db.commit()

    return {"access_token": access_token, "token_type": "bearer", "role": user.role.value}

@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    audit_log = models.AuditLog(
        user_id=current_user.id,
        action="LOGOUT",
        ip_address=get_client_ip(request),
        details="User logged out"
    )
    db.add(audit_log)
    db.commit()
    return {"message": "Successfully logged out"}

@router.post("/mfa/setup")
def mfa_setup(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    secret = security.generate_totp_secret()
    current_user.mfa_secret = secret
    db.commit()
    
    uri = security.get_totp_uri(secret, current_user.username)
    qr_b64 = security.generate_qr_code_base64(uri)
    
    return {"secret": secret, "qr_code_base64": qr_b64}

class MFAVerifyRequest(schemas.BaseModel):
    code: str

@router.post("/mfa/verify")
def mfa_verify(req: MFAVerifyRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if not current_user.mfa_secret:
        raise HTTPException(status_code=400, detail="MFA not setup")
        
    if security.verify_totp(current_user.mfa_secret, req.code):
        current_user.mfa_enabled = True
        db.commit()
        return {"message": "MFA enabled"}
    else:
        raise HTTPException(status_code=400, detail="Invalid MFA code")

class ChangePasswordRequest(schemas.BaseModel):
    old_password: str
    new_password: str

@router.post("/change-password")
def change_password(req: ChangePasswordRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if not security.verify_password(req.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect old password")
        
    try:
        validate_password_policy(req.new_password)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    current_user.hashed_password = security.get_password_hash(req.new_password)
    db.query(models.UserSession).filter(models.UserSession.user_id == current_user.id).update({"is_active": False})
    db.commit()
    
    return {"message": "Password changed successfully"}
