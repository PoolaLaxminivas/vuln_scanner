from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional, Dict
import json
from .. import models, schemas
from ..dependencies import get_current_user, RoleChecker
from ..database import get_db

router = APIRouter(prefix="/assets", tags=["assets"])

@router.post("/", response_model=schemas.AssetResponse)
def create_asset(asset: schemas.AssetCreate, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "security_analyst", "soc_engineer"]))):
    if not asset.ip_address and not asset.domain:
        raise HTTPException(status_code=400, detail="At least one of IP address or domain must be provided")
        
    db_asset = models.Asset(**asset.model_dump())
    db.add(db_asset)
    
    audit_log = models.AuditLog(
        user_id=current_user.id,
        action="CREATE_ASSET",
        resource=f"Asset:{asset.name}",
        details=f"Type: {asset.asset_type.value}"
    )
    db.add(audit_log)
    db.commit()
    db.refresh(db_asset)
    return db_asset

@router.get("/", response_model=List[schemas.AssetResponse])
def list_assets(
    search: Optional[str] = None,
    asset_type: Optional[models.AssetType] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Asset)
    
    if search:
        query = query.filter((models.Asset.name.ilike(f"%{search}%")) | (models.Asset.ip_address.ilike(f"%{search}%")) | (models.Asset.domain.ilike(f"%{search}%")))
    if asset_type:
        query = query.filter(models.Asset.asset_type == asset_type)
        
    return query.offset(skip).limit(limit).all()

@router.get("/stats/summary")
def asset_stats_summary(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    total = db.query(func.count(models.Asset.id)).scalar()
    
    by_type = db.query(models.Asset.asset_type, func.count(models.Asset.id)).group_by(models.Asset.asset_type).all()
    type_counts = {t.value: c for t, c in by_type}
    
    # ensure all types are present
    for atype in models.AssetType:
        if atype.value not in type_counts:
            type_counts[atype.value] = 0
            
    return {
        "total": total,
        "by_type": type_counts
    }

@router.get("/{asset_id}", response_model=schemas.AssetResponse)
def get_asset(asset_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset

@router.patch("/{asset_id}", response_model=schemas.AssetResponse)
def update_asset(asset_id: int, asset_in: schemas.AssetUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin", "security_analyst", "soc_engineer"]))):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
        
    update_data = asset_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(asset, field, value)
        
    audit_log = models.AuditLog(
        user_id=current_user.id,
        action="UPDATE_ASSET",
        resource=f"Asset:{asset.name}"
    )
    db.add(audit_log)
    db.commit()
    db.refresh(asset)
    return asset

@router.delete("/{asset_id}")
def delete_asset(asset_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    asset = db.query(models.Asset).filter(models.Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
        
    db.delete(asset)
    
    audit_log = models.AuditLog(
        user_id=current_user.id,
        action="DELETE_ASSET",
        resource=f"Asset:{asset.name}"
    )
    db.add(audit_log)
    db.commit()
    return {"message": "Asset deleted successfully"}
