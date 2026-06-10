import subprocess
import json
from .. import models
from ..database import SessionLocal
from datetime import datetime
import httpx

class WebScanner:
    def run_web_scan(self, scan_id: int, asset_id: int):
        db = SessionLocal()
        scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
        asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
        
        if not scan or not asset:
            db.close()
            return
            
        scan.status = models.ScanStatus.running
        scan.started_at = datetime.utcnow()
        db.commit()
        
        target = f"http://{asset.ip_address if asset.ip_address else asset.domain}"
        vulnerabilities_found = 0
        
        try:
            response = httpx.get(target, follow_redirects=True, verify=False, timeout=10.0)
            headers = response.headers
            
            missing_headers = []
            expected_headers = ['X-Frame-Options', 'X-Content-Type-Options', 'Strict-Transport-Security', 'Content-Security-Policy']
            for h in expected_headers:
                if h not in headers:
                    missing_headers.append(h)
                    
            if missing_headers:
                vuln = models.Vulnerability(
                    scan_id=scan.id,
                    title="Missing Security Headers",
                    description=f"The following security headers are missing: {', '.join(missing_headers)}",
                    severity=models.Severity.low,
                    cvss_score=3.0,
                    status=models.VulnStatus.open
                )
                db.add(vuln)
                vulnerabilities_found += 1
                
            server_header = headers.get('Server')
            if server_header:
                vuln = models.Vulnerability(
                    scan_id=scan.id,
                    title="Server Information Exposure",
                    description=f"The Server header is exposed: {server_header}",
                    severity=models.Severity.info,
                    cvss_score=0.0,
                    status=models.VulnStatus.open
                )
                db.add(vuln)
                vulnerabilities_found += 1
                
            scan.status = models.ScanStatus.completed
            scan.completed_at = datetime.utcnow()
        except Exception as e:
            scan.status = models.ScanStatus.failed
            scan.completed_at = datetime.utcnow()
            
        db.commit()
        db.close()
        
class NiktoScanner:
    def run_nikto_scan(self, scan_id: int, asset_id: int):
        db = SessionLocal()
        scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
        asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
        
        if not scan or not asset:
            db.close()
            return
            
        scan.status = models.ScanStatus.running
        scan.started_at = datetime.utcnow()
        db.commit()
        
        target = asset.domain if asset.domain else asset.ip_address
        try:
            # nikto -h {target} -Format json
            result = subprocess.run(["nikto", "-h", target, "-Format", "json"], capture_output=True, text=True)
            
            raw_output = result.stdout
            
            scan_result = models.ScanResult(
                scan_id=scan.id,
                raw_output=raw_output,
                tool_used="nikto"
            )
            db.add(scan_result)
            
            # Simple parse mapping to Vulnerability (if valid json output from nikto)
            try:
                data = json.loads(raw_output)
                for item in data.get("vulnerabilities", []):
                    vuln = models.Vulnerability(
                        scan_id=scan.id,
                        title=item.get("msg", "Nikto finding"),
                        description=item.get("msg"),
                        severity=models.Severity.medium, # Default mapping
                        cvss_score=5.0
                    )
                    db.add(vuln)
            except:
                pass
                
            scan.status = models.ScanStatus.completed
            scan.completed_at = datetime.utcnow()
        except Exception as e:
            scan.status = models.ScanStatus.failed
            scan.completed_at = datetime.utcnow()
            db.add(models.ScanResult(scan_id=scan.id, raw_output=str(e), tool_used="nikto_error"))
            
        db.commit()
        db.close()

class SslScanner:
    def run_ssl_scan(self, scan_id: int, asset_id: int):
        db = SessionLocal()
        scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
        asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
        
        if not scan or not asset:
            db.close()
            return
            
        scan.status = models.ScanStatus.running
        scan.started_at = datetime.utcnow()
        db.commit()
        
        target = asset.domain if asset.domain else asset.ip_address
        
        try:
            import socket
            import ssl
            context = ssl.create_default_context()
            with socket.create_connection((target, 443)) as sock:
                with context.wrap_socket(sock, server_hostname=target) as ssock:
                    cert = ssock.getpeercert()
                    
                    # check expiry
                    not_after = cert.get('notAfter')
                    if not_after:
                        # parse datetime, check if expired (simplified)
                        vuln = models.Vulnerability(
                            scan_id=scan.id,
                            title="SSL Certificate Check",
                            description=f"Cert valid until: {not_after}",
                            severity=models.Severity.info,
                            cvss_score=0.0
                        )
                        db.add(vuln)
            
            scan.status = models.ScanStatus.completed
            scan.completed_at = datetime.utcnow()
        except Exception as e:
            scan.status = models.ScanStatus.failed
            scan.completed_at = datetime.utcnow()
            db.add(models.ScanResult(scan_id=scan.id, raw_output=str(e), tool_used="ssl_error"))
            
        db.commit()
        db.close()
