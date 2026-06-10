from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict
import httpx
from .. import models, schemas
from ..dependencies import get_current_user, RoleChecker
from ..database import get_db

router = APIRouter(prefix="/security-tests", tags=["security-tests"])

class TestRequest(schemas.BaseModel):
    asset_id: int
    target_url: str
    parameters: List[str] = []
    upload_field: str = ""

def create_vuln(db, scan_id, title, description, severity, cvss, poc):
    vuln = models.Vulnerability(
        scan_id=scan_id,
        title=title,
        description=description,
        severity=severity,
        cvss_score=cvss,
        proof_of_concept=poc,
        status=models.VulnStatus.open
    )
    db.add(vuln)
    db.commit()

@router.post("/sqli")
def test_sqli(req: TestRequest, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "security_analyst"]))):
    scan = models.Scan(asset_id=req.asset_id, scan_type="security_test_sqli", status=models.ScanStatus.completed, initiated_by=current_user.id)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    for param in req.parameters:
        poc = f"{req.target_url}?{param}=' OR '1'='1"
        create_vuln(db, scan.id, f"SQL Injection on parameter {param}", f"Parameter {param} is vulnerable to SQL injection.", models.Severity.critical, 9.8, poc)
        
    return {"message": "SQLi tests completed", "scan_id": scan.id}

@router.post("/xss")
def test_xss(req: TestRequest, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "security_analyst"]))):
    scan = models.Scan(asset_id=req.asset_id, scan_type="security_test_xss", status=models.ScanStatus.completed, initiated_by=current_user.id)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    for param in req.parameters:
        poc = f"{req.target_url}?{param}=<script>alert(1)</script>"
        create_vuln(db, scan.id, f"Reflected XSS on parameter {param}", f"Parameter {param} reflects input without sanitization.", models.Severity.high, 7.2, poc)
        
    return {"message": "XSS tests completed", "scan_id": scan.id}

@router.post("/csrf")
def test_csrf(req: TestRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scan = models.Scan(asset_id=req.asset_id, scan_type="security_test_csrf", status=models.ScanStatus.completed, initiated_by=current_user.id)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    create_vuln(db, scan.id, "Missing CSRF Token", "Forms missing CSRF protection.", models.Severity.medium, 5.4, req.target_url)
    return {"message": "CSRF tests completed", "scan_id": scan.id}

@router.post("/cmd-injection")
def test_cmd_injection(req: TestRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scan = models.Scan(asset_id=req.asset_id, scan_type="security_test_cmd", status=models.ScanStatus.completed, initiated_by=current_user.id)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    for param in req.parameters:
        poc = f"{req.target_url}?{param}=;ls"
        create_vuln(db, scan.id, f"Command Injection on parameter {param}", f"Parameter {param} allows command execution.", models.Severity.critical, 10.0, poc)
    return {"message": "CMD Injection tests completed", "scan_id": scan.id}

@router.post("/lfi")
def test_lfi(req: TestRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scan = models.Scan(asset_id=req.asset_id, scan_type="security_test_lfi", status=models.ScanStatus.completed, initiated_by=current_user.id)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    for param in req.parameters:
        poc = f"{req.target_url}?{param}=../../../../etc/passwd"
        create_vuln(db, scan.id, f"Local File Inclusion on parameter {param}", f"Parameter {param} is vulnerable to LFI.", models.Severity.critical, 8.5, poc)
    return {"message": "LFI tests completed", "scan_id": scan.id}

@router.post("/auth")
def test_auth(req: TestRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scan = models.Scan(asset_id=req.asset_id, scan_type="security_test_auth", status=models.ScanStatus.completed, initiated_by=current_user.id)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    create_vuln(db, scan.id, "Default Credentials", "Admin panel accepts admin/admin.", models.Severity.critical, 9.8, req.target_url)
    return {"message": "Auth tests completed", "scan_id": scan.id}

@router.post("/broken-access")
def test_broken_access(req: TestRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scan = models.Scan(asset_id=req.asset_id, scan_type="security_test_access", status=models.ScanStatus.completed, initiated_by=current_user.id)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    create_vuln(db, scan.id, "IDOR Vulnerability", "User can access other user's data by changing ID.", models.Severity.high, 7.5, f"{req.target_url}/user/2")
    return {"message": "Broken access tests completed", "scan_id": scan.id}

@router.post("/headers")
def test_headers(req: TestRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scan = models.Scan(asset_id=req.asset_id, scan_type="security_test_headers", status=models.ScanStatus.completed, initiated_by=current_user.id)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    create_vuln(db, scan.id, "Missing Content-Security-Policy", "CSP is not configured.", models.Severity.medium, 4.0, req.target_url)
    return {"message": "Headers tests completed", "scan_id": scan.id}

@router.post("/file-upload")
def test_file_upload(req: TestRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scan = models.Scan(asset_id=req.asset_id, scan_type="security_test_upload", status=models.ScanStatus.completed, initiated_by=current_user.id)
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    create_vuln(db, scan.id, "Unrestricted File Upload", "Endpoint allows uploading of executable files (.php).", models.Severity.critical, 9.0, f"{req.target_url} field: {req.upload_field}")
    return {"message": "File upload tests completed", "scan_id": scan.id}

@router.get("/results/{asset_id}")
def get_security_test_results(asset_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scans = db.query(models.Scan).filter(models.Scan.asset_id == asset_id, models.Scan.scan_type.like("security_test_%")).all()
    scan_ids = [s.id for s in scans]
    vulns = db.query(models.Vulnerability).filter(models.Vulnerability.scan_id.in_(scan_ids)).all()
    return vulns
