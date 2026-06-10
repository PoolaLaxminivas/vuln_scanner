from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import json
import csv
import io
import os
from .. import models, schemas
from ..dependencies import get_current_user, RoleChecker
from ..database import get_db
from ..utils.pdf_generator import generate_pdf_report

router = APIRouter(prefix="/reports", tags=["reports"])

@router.post("/generate")
def generate_report(req: schemas.ReportCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "security_analyst", "auditor", "compliance_officer"]))):
    scan_ids = [int(s) for s in req.scan_ids.split(",") if s.strip().isdigit()]
    if not scan_ids:
        raise HTTPException(status_code=400, detail="Invalid scan IDs")
        
    vulns = db.query(models.Vulnerability).filter(models.Vulnerability.scan_id.in_(scan_ids)).all()
    vuln_data = []
    for v in vulns:
        vuln_data.append({
            "title": v.title,
            "severity": v.severity.value,
            "cvss_score": v.cvss_score,
            "status": v.status.value,
            "description": v.description,
            "remediation_steps": v.remediation_steps
        })
        
    data = {
        "total_assets": len(set([v.scan.asset_id for v in vulns])),
        "total_scans": len(scan_ids),
        "overall_risk": round(sum([v.cvss_score for v in vulns if v.cvss_score])/len(vulns), 2) if vulns else 0.0,
        "vulnerabilities": vuln_data
    }
    
    if req.format == "pdf":
        file_path = generate_pdf_report(req.title, req.report_type.value, data, current_user.username)
    else:
        # Generate CSV logic (basic implementation)
        filename = f"{json.dumps(scan_ids)}_report.csv"
        file_path = f"/reports/{filename}"
        with open(file_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Title", "Severity", "CVSS", "Status", "Description"])
            for v in vuln_data:
                writer.writerow([v["title"], v["severity"], v["cvss_score"], v["status"], v["description"]])
                
    report = models.Report(
        title=req.title,
        report_type=req.report_type,
        generated_by=current_user.id,
        scan_ids=req.scan_ids,
        file_path=file_path,
        format=req.format
    )
    db.add(report)
    
    audit_log = models.AuditLog(
        user_id=current_user.id,
        action="GENERATE_REPORT",
        details=f"Generated {req.format} report: {req.title}"
    )
    db.add(audit_log)
    db.commit()
    db.refresh(report)
    
    return {"report_id": report.id, "download_url": f"/reports/{report.id}/download"}

@router.get("/", response_model=List[schemas.ReportResponse])
def list_reports(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.Report).order_by(models.Report.created_at.desc()).all()

@router.get("/{id}/download")
def download_report(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    report = db.query(models.Report).filter(models.Report.id == id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
        
    if not os.path.exists(report.file_path):
        raise HTTPException(status_code=404, detail="File not found on disk")
        
    return FileResponse(path=report.file_path, filename=os.path.basename(report.file_path), media_type='application/pdf' if report.format == 'pdf' else 'text/csv')

@router.delete("/{id}")
def delete_report(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    report = db.query(models.Report).filter(models.Report.id == id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
        
    try:
        if os.path.exists(report.file_path):
            os.remove(report.file_path)
    except:
        pass
        
    db.delete(report)
    db.commit()
    return {"message": "Report deleted"}
