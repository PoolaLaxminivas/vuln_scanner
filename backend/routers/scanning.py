from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas
from ..dependencies import get_current_user, RoleChecker
from ..database import get_db
from ..scanners.web_scanner import WebScanner, NiktoScanner, SslScanner

router = APIRouter(prefix="/scanning", tags=["scanning"])

web_scanner = WebScanner()
nikto_scanner = NiktoScanner()
ssl_scanner = SslScanner()

@router.post("/web/{asset_id}")
def run_web_scan(asset_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
        
    scan = models.Scan(
        asset_id=asset_id,
        scan_type="web",
        status=models.ScanStatus.pending,
        initiated_by=current_user.id
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    background_tasks.add_task(web_scanner.run_web_scan, scan.id, asset.id)
    return {"scan_id": scan.id, "message": "Web scan started"}

@router.post("/nikto/{asset_id}")
def run_nikto_scan(asset_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
        
    scan = models.Scan(
        asset_id=asset_id,
        scan_type="nikto",
        status=models.ScanStatus.pending,
        initiated_by=current_user.id
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    background_tasks.add_task(nikto_scanner.run_nikto_scan, scan.id, asset.id)
    return {"scan_id": scan.id, "message": "Nikto scan started"}

@router.post("/ssl/{asset_id}")
def run_ssl_scan(asset_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
        
    scan = models.Scan(
        asset_id=asset_id,
        scan_type="ssl",
        status=models.ScanStatus.pending,
        initiated_by=current_user.id
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    background_tasks.add_task(ssl_scanner.run_ssl_scan, scan.id, asset.id)
    return {"scan_id": scan.id, "message": "SSL scan started"}

@router.get("/scans", response_model=List[schemas.ScanResponse])
def get_all_scans(status: Optional[str] = None, type: Optional[str] = None, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    query = db.query(models.Scan)
    if status:
        query = query.filter(models.Scan.status == status)
    if type:
        query = query.filter(models.Scan.scan_type == type)
    return query.all()

@router.get("/scans/{id}")
def get_scan_detail(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scan = db.query(models.Scan).filter(models.Scan.id == id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
        
    vulnerabilities = db.query(models.Vulnerability).filter(models.Vulnerability.scan_id == scan.id).all()
    results = db.query(models.ScanResult).filter(models.ScanResult.scan_id == scan.id).all()
    
    return {
        "scan": scan,
        "vulnerabilities": vulnerabilities,
        "results": results
    }
