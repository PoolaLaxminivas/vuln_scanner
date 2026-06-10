import json
from .. import models
from ..database import SessionLocal
from datetime import datetime

class ApiScanner:
    def run_api_scan(self, scan_id: int, asset_id: int):
        db = SessionLocal()
        scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
        asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
        
        if not scan or not asset:
            db.close()
            return
            
        scan.status = models.ScanStatus.running
        scan.started_at = datetime.utcnow()
        db.commit()
        
        # simulated API scanning logic
        try:
            vuln = models.Vulnerability(
                scan_id=scan.id,
                title="API Authentication Missing",
                description="The API endpoint lacks authentication mechanisms.",
                severity=models.Severity.high,
                cvss_score=7.5,
                status=models.VulnStatus.open
            )
            db.add(vuln)
            
            scan.status = models.ScanStatus.completed
            scan.completed_at = datetime.utcnow()
        except Exception as e:
            scan.status = models.ScanStatus.failed
            scan.completed_at = datetime.utcnow()
            
        db.commit()
        db.close()
