import nmap
import json
from .. import models
from ..database import SessionLocal
from datetime import datetime

class NmapScanner:
    def __init__(self):
        self.nm = nmap.PortScanner()

    def _get_target(self, asset: models.Asset):
        return asset.ip_address if asset.ip_address else asset.domain

    def run_scan(self, scan_id: int, asset_id: int, scan_type: str):
        db = SessionLocal()
        scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
        asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
        
        if not scan or not asset:
            db.close()
            return
            
        target = self._get_target(asset)
        
        args = ""
        if scan_type == "basic":
            args = "-T4 -F --open"
        elif scan_type == "full":
            args = "-T4 -p- --open"
        elif scan_type == "service":
            args = "-T4 -sV -F"
        elif scan_type == "os":
            args = "-T4 -O -F"
        elif scan_type == "stealth":
            args = "-T2 -sS -F"
        else:
            args = "-T4 -F"
            
        scan.status = models.ScanStatus.running
        scan.started_at = datetime.utcnow()
        db.commit()
        
        try:
            self.nm.scan(hosts=target, arguments=args)
            raw_output = self.nm.csv()
            
            # Parse results and update asset
            open_ports = []
            services = {}
            os_info = ""
            
            if target in self.nm.all_hosts():
                host_data = self.nm[target]
                if 'tcp' in host_data:
                    for port, port_data in host_data['tcp'].items():
                        if port_data['state'] == 'open':
                            open_ports.append(port)
                            services[str(port)] = {
                                "name": port_data.get('name', ''),
                                "product": port_data.get('product', ''),
                                "version": port_data.get('version', '')
                            }
                
                if 'osmatch' in host_data and host_data['osmatch']:
                    os_info = host_data['osmatch'][0].get('name', '')
            
            asset.open_ports = json.dumps(open_ports)
            asset.services = json.dumps(services)
            if os_info:
                asset.os_info = os_info
                
            scan_result = models.ScanResult(
                scan_id=scan.id,
                raw_output=raw_output,
                tool_used="nmap"
            )
            db.add(scan_result)
            
            scan.status = models.ScanStatus.completed
            scan.completed_at = datetime.utcnow()
            
        except Exception as e:
            scan.status = models.ScanStatus.failed
            scan.completed_at = datetime.utcnow()
            scan_result = models.ScanResult(
                scan_id=scan.id,
                raw_output=str(e),
                tool_used="nmap_error"
            )
            db.add(scan_result)
            
        db.commit()
        db.close()
