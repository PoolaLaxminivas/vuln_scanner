from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Any
import socket
import ssl
from .. import models, schemas
from ..dependencies import get_current_user
from ..database import get_db
from ..scanners.nmap_scanner import NmapScanner

router = APIRouter(prefix="/discovery", tags=["discovery"])
nmap_scanner = NmapScanner()

class ScanRequest(schemas.BaseModel):
    asset_id: int
    scan_type: str # basic|full|service|os|stealth

@router.post("/scan")
def start_scan(req: ScanRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    asset = db.query(models.Asset).filter(models.Asset.id == req.asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
        
    valid_types = ["basic", "full", "service", "os", "stealth"]
    if req.scan_type not in valid_types:
        raise HTTPException(status_code=400, detail="Invalid scan type")
        
    scan = models.Scan(
        asset_id=req.asset_id,
        scan_type=req.scan_type,
        status=models.ScanStatus.pending,
        initiated_by=current_user.id
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)
    
    background_tasks.add_task(nmap_scanner.run_scan, scan.id, asset.id, req.scan_type)
    
    return {"scan_id": scan.id, "status": scan.status.value, "message": "Scan started in background"}

@router.get("/scan/{scan_id}/status")
def get_scan_status(scan_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scan = db.query(models.Scan).filter(models.Scan.id == scan_id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
        
    return {
        "scan_id": scan.id,
        "status": scan.status.value,
        "started_at": scan.started_at,
        "completed_at": scan.completed_at
    }

@router.get("/scan/{scan_id}/results")
def get_scan_results(scan_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    results = db.query(models.ScanResult).filter(models.ScanResult.scan_id == scan_id).all()
    return results

@router.get("/asset/{asset_id}/scans")
def get_asset_scans(asset_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    scans = db.query(models.Scan).filter(models.Scan.asset_id == asset_id).all()
    return scans

@router.get("/ssl/{domain}")
def check_ssl(domain: str):
    try:
        context = ssl.create_default_context()
        with socket.create_connection((domain, 443)) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                return cert
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/dns/{domain}")
def dns_lookup(domain: str):
    try:
        addr_info = socket.getaddrinfo(domain, None)
        ips = list(set([info[4][0] for info in addr_info]))
        return {"domain": domain, "ips": ips}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, scan_id: int):
        await websocket.accept()
        if scan_id not in self.active_connections:
            self.active_connections[scan_id] = []
        self.active_connections[scan_id].append(websocket)

    def disconnect(self, websocket: WebSocket, scan_id: int):
        if scan_id in self.active_connections and websocket in self.active_connections[scan_id]:
            self.active_connections[scan_id].remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

@router.websocket("/ws/{scan_id}")
async def websocket_endpoint(websocket: WebSocket, scan_id: int):
    await manager.connect(websocket, scan_id)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.send_personal_message(f"Update for {scan_id}: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket, scan_id)
