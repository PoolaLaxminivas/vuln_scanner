from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Enum, Float, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from .database import Base

class UserRole(enum.Enum):
    admin = "admin"
    security_analyst = "security_analyst"
    soc_engineer = "soc_engineer"
    auditor = "auditor"
    compliance_officer = "compliance_officer"

class ScanStatus(enum.Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"

class Severity(enum.Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"

class VulnStatus(enum.Enum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"
    false_positive = "false_positive"

class AssetType(enum.Enum):
    web = "web"
    network = "network"
    api = "api"
    server = "server"

class ReportType(enum.Enum):
    summary = "summary"
    detailed = "detailed"
    compliance = "compliance"
    executive = "executive"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.security_analyst, nullable=False)
    is_active = Column(Boolean, default=True)
    mfa_secret = Column(String, nullable=True)
    mfa_enabled = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)

    sessions = relationship("UserSession", back_populates="user")
    scans = relationship("Scan", back_populates="initiator")
    remediation_tasks = relationship("RemediationTask", back_populates="assignee")
    reports = relationship("Report", back_populates="generator")
    audit_logs = relationship("AuditLog", back_populates="user")

class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    token_hash = Column(String, unique=True, index=True, nullable=False)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_active = Column(Boolean, default=True)

    user = relationship("User", back_populates="sessions")

class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    ip_address = Column(String, nullable=True)
    domain = Column(String, nullable=True)
    asset_type = Column(Enum(AssetType), nullable=False)
    os_info = Column(String, nullable=True)
    open_ports = Column(Text, nullable=True) # JSON text
    services = Column(Text, nullable=True) # JSON text
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    scans = relationship("Scan", back_populates="asset")

class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)
    scan_type = Column(String, nullable=False)
    status = Column(Enum(ScanStatus), default=ScanStatus.pending)
    initiated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    asset = relationship("Asset", back_populates="scans")
    initiator = relationship("User", back_populates="scans")
    results = relationship("ScanResult", back_populates="scan")
    vulnerabilities = relationship("Vulnerability", back_populates="scan")

class ScanResult(Base):
    __tablename__ = "scan_results"

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=False)
    raw_output = Column(Text, nullable=True)
    tool_used = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    scan = relationship("Scan", back_populates="results")

class Vulnerability(Base):
    __tablename__ = "vulnerabilities"

    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    severity = Column(Enum(Severity), nullable=False)
    cvss_score = Column(Float, nullable=True)
    cve_id = Column(String, nullable=True)
    cwe_id = Column(String, nullable=True)
    affected_component = Column(String, nullable=True)
    remediation_steps = Column(Text, nullable=True)
    status = Column(Enum(VulnStatus), default=VulnStatus.open)
    proof_of_concept = Column(Text, nullable=True)
    discovered_at = Column(DateTime(timezone=True), server_default=func.now())

    scan = relationship("Scan", back_populates="vulnerabilities")
    risk_score = relationship("RiskScore", back_populates="vulnerability", uselist=False)
    remediation_task = relationship("RemediationTask", back_populates="vulnerability", uselist=False)

class RiskScore(Base):
    __tablename__ = "risk_scores"

    id = Column(Integer, primary_key=True, index=True)
    vulnerability_id = Column(Integer, ForeignKey("vulnerabilities.id"), unique=True, nullable=False)
    cvss_base = Column(Float, nullable=True)
    cvss_temporal = Column(Float, nullable=True)
    cvss_environmental = Column(Float, nullable=True)
    overall_score = Column(Float, nullable=True)
    risk_level = Column(String, nullable=True)
    exploitability = Column(Float, nullable=True)
    impact = Column(Float, nullable=True)
    calculated_at = Column(DateTime(timezone=True), server_default=func.now())

    vulnerability = relationship("Vulnerability", back_populates="risk_score")

class RemediationTask(Base):
    __tablename__ = "remediation_tasks"

    id = Column(Integer, primary_key=True, index=True)
    vulnerability_id = Column(Integer, ForeignKey("vulnerabilities.id"), unique=True, nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(String, nullable=False, default="open") # open, in_progress, resolved, reopened
    priority = Column(String, nullable=False, default="medium")
    sla_deadline = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    vulnerability = relationship("Vulnerability", back_populates="remediation_task")
    assignee = relationship("User", back_populates="remediation_tasks")

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    report_type = Column(Enum(ReportType), nullable=False)
    generated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    scan_ids = Column(Text, nullable=False) # JSON text array
    file_path = Column(String, nullable=False)
    format = Column(String, nullable=False) # pdf, csv
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    generator = relationship("User", back_populates="reports")

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)
    resource = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="audit_logs")

class Integration(Base):
    __tablename__ = "integrations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False) # jira, servicenow, siem
    config = Column(Text, nullable=False) # JSON text (encrypted)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
