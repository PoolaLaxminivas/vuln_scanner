from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional, List, Any
from datetime import datetime
from .models import UserRole, ScanStatus, Severity, VulnStatus, AssetType, ReportType

class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: UserRole = UserRole.security_analyst

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    mfa_enabled: bool
    created_at: datetime
    last_login: Optional[datetime]
    
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[UserRole] = None

class AssetBase(BaseModel):
    name: str
    ip_address: Optional[str] = None
    domain: Optional[str] = None
    asset_type: AssetType

class AssetCreate(AssetBase):
    pass

class AssetUpdate(AssetBase):
    pass

class AssetResponse(AssetBase):
    id: int
    os_info: Optional[str] = None
    open_ports: Optional[str] = None
    services: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ScanBase(BaseModel):
    scan_type: str

class ScanCreate(ScanBase):
    asset_id: int

class ScanResponse(ScanBase):
    id: int
    asset_id: int
    status: ScanStatus
    initiated_by: int
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class VulnerabilityBase(BaseModel):
    title: str
    description: Optional[str] = None
    severity: Severity
    cvss_score: Optional[float] = None
    cve_id: Optional[str] = None
    cwe_id: Optional[str] = None
    affected_component: Optional[str] = None
    remediation_steps: Optional[str] = None
    status: VulnStatus = VulnStatus.open
    proof_of_concept: Optional[str] = None

class VulnerabilityCreate(VulnerabilityBase):
    scan_id: int

class VulnerabilityResponse(VulnerabilityBase):
    id: int
    scan_id: int
    discovered_at: datetime

    model_config = ConfigDict(from_attributes=True)
    
class RiskScoreBase(BaseModel):
    cvss_base: Optional[float] = None
    cvss_temporal: Optional[float] = None
    cvss_environmental: Optional[float] = None
    overall_score: Optional[float] = None
    risk_level: Optional[str] = None
    exploitability: Optional[float] = None
    impact: Optional[float] = None

class RiskScoreCreate(RiskScoreBase):
    vulnerability_id: int

class RiskScoreResponse(RiskScoreBase):
    id: int
    vulnerability_id: int
    calculated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class RemediationTaskBase(BaseModel):
    assigned_to: Optional[int] = None
    status: str = "open"
    priority: str = "medium"
    sla_deadline: Optional[datetime] = None
    notes: Optional[str] = None

class RemediationTaskCreate(RemediationTaskBase):
    vulnerability_id: int

class RemediationTaskResponse(RemediationTaskBase):
    id: int
    vulnerability_id: int
    created_at: datetime
    resolved_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class ReportBase(BaseModel):
    title: str
    report_type: ReportType
    scan_ids: str
    format: str

class ReportCreate(ReportBase):
    pass

class ReportResponse(ReportBase):
    id: int
    generated_by: int
    file_path: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class AuditLogBase(BaseModel):
    action: str
    resource: Optional[str] = None
    ip_address: Optional[str] = None
    details: Optional[str] = None

class AuditLogCreate(AuditLogBase):
    pass

class AuditLogResponse(AuditLogBase):
    id: int
    user_id: Optional[int]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class IntegrationBase(BaseModel):
    name: str
    config: str
    is_active: bool = True

class IntegrationCreate(IntegrationBase):
    pass

class IntegrationResponse(IntegrationBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
