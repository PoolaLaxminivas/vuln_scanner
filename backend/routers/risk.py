from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any
from .. import models, schemas
from ..dependencies import get_current_user, RoleChecker
from ..database import get_db
from ..utils.cvss import calculate_cvss_3_1

router = APIRouter(prefix="/risk", tags=["risk"])

class CVSSMetrics(schemas.BaseModel):
    AV: str
    AC: str
    PR: str
    UI: str
    S: str
    C: str
    I: str
    A: str

@router.post("/calculate/{vulnerability_id}")
def calculate_risk(vulnerability_id: int, metrics: CVSSMetrics, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "security_analyst"]))):
    vuln = db.query(models.Vulnerability).filter(models.Vulnerability.id == vulnerability_id).first()
    if not vuln:
        raise HTTPException(status_code=404, detail="Vulnerability not found")
        
    result = calculate_cvss_3_1(metrics.model_dump())
    
    score = result["score"]
    severity_str = result["severity"]
    
    vuln.cvss_score = score
    vuln.severity = models.Severity(severity_str)
    
    risk_score = db.query(models.RiskScore).filter(models.RiskScore.vulnerability_id == vuln.id).first()
    if not risk_score:
        risk_score = models.RiskScore(vulnerability_id=vuln.id)
        db.add(risk_score)
        
    risk_score.cvss_base = score
    risk_score.overall_score = score
    risk_score.risk_level = severity_str
    risk_score.exploitability = result["exploitability"]
    risk_score.impact = result["impact"]
    
    db.commit()
    
    return {
        "cvss_score": score,
        "severity": severity_str,
        "risk_level": severity_str,
        "risk_detail": "Calculated successfully"
    }

@router.post("/calculate-all/{scan_id}")
def calculate_all(scan_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "security_analyst"]))):
    vulns = db.query(models.Vulnerability).filter(models.Vulnerability.scan_id == scan_id).all()
    
    for vuln in vulns:
        if not vuln.cvss_score:
            vuln.cvss_score = 5.0
            vuln.severity = models.Severity.medium
    
    db.commit()
    return {"message": f"Calculated risk for {len(vulns)} vulnerabilities"}

@router.get("/summary")
def get_risk_summary(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    total_vulns = db.query(func.count(models.Vulnerability.id)).scalar()
    
    by_severity = db.query(models.Vulnerability.severity, func.count(models.Vulnerability.id)).group_by(models.Vulnerability.severity).all()
    severity_counts = {s.value: c for s, c in by_severity}
    
    avg_cvss = db.query(func.avg(models.Vulnerability.cvss_score)).scalar() or 0.0
    
    resolved = db.query(func.count(models.Vulnerability.id)).filter(models.Vulnerability.status == models.VulnStatus.resolved).scalar()
    remediation_rate = (resolved / total_vulns * 100) if total_vulns > 0 else 0.0
    
    return {
        "total_vulnerabilities": total_vulns,
        "by_severity": severity_counts,
        "avg_cvss": round(avg_cvss, 2),
        "remediation_rate": round(remediation_rate, 2)
    }

@router.get("/heatmap")
def get_risk_heatmap(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    assets = db.query(models.Asset).all()
    heatmap = []
    
    for asset in assets:
        scan_ids = [s.id for s in asset.scans]
        if not scan_ids:
            continue
            
        vulns = db.query(models.Vulnerability).filter(models.Vulnerability.scan_id.in_(scan_ids)).all()
        counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
        for v in vulns:
            counts[v.severity.value] += 1
            
        heatmap.append({
            "asset_name": asset.name,
            **counts
        })
        
    return heatmap

@router.get("/top-vulnerabilities")
def get_top_vulnerabilities(limit: int = 10, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    vulns = db.query(models.Vulnerability).order_by(models.Vulnerability.cvss_score.desc().nullslast()).limit(limit).all()
    return vulns
