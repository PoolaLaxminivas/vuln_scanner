from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List, Dict
from .. import models, schemas
from ..dependencies import get_current_user
from ..database import get_db

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/metrics")
def get_dashboard_metrics(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    total_assets = db.query(func.count(models.Asset.id)).scalar()
    total_scans = db.query(func.count(models.Scan.id)).scalar()
    total_vulns = db.query(func.count(models.Vulnerability.id)).scalar()
    critical_issues = db.query(func.count(models.Vulnerability.id)).filter(models.Vulnerability.severity == models.Severity.critical).scalar()
    open_findings = db.query(func.count(models.Vulnerability.id)).filter(models.Vulnerability.status == models.VulnStatus.open).scalar()
    closed_findings = db.query(func.count(models.Vulnerability.id)).filter(models.Vulnerability.status == models.VulnStatus.resolved).scalar()
    
    avg_cvss = db.query(func.avg(models.Vulnerability.cvss_score)).scalar() or 0.0
    
    remediation_rate = (closed_findings / total_vulns * 100) if total_vulns > 0 else 0.0
    
    return {
        "total_assets_scanned": total_assets,
        "total_scans": total_scans,
        "vulnerabilities_found": total_vulns,
        "critical_issues": critical_issues,
        "high_risk_assets": 0, # requires logic
        "cvss_average_score": round(avg_cvss, 2),
        "remediation_rate": round(remediation_rate, 2),
        "open_findings": open_findings,
        "closed_findings": closed_findings,
        "false_positive_ratio": 0.0,
        "mean_time_to_remediate": 0.0,
        "scans_this_week": total_scans,
        "new_vulns_this_week": total_vulns
    }

@router.get("/trend")
def get_dashboard_trend(days: int = 30, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    # Mocked trend data for dashboard
    trend = []
    base_date = datetime.utcnow() - timedelta(days=days)
    for i in range(days):
        day = base_date + timedelta(days=i)
        trend.append({
            "date": day.strftime("%Y-%m-%d"),
            "scans": i % 5,
            "vulns_found": i % 10,
            "resolved": i % 3
        })
    return trend

@router.get("/asset-risk-ranking")
def get_asset_risk_ranking(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    assets = db.query(models.Asset).all()
    ranking = []
    for a in assets:
        ranking.append({
            "id": a.id,
            "name": a.name,
            "total_risk_score": 100.0 # mock
        })
    return ranking
