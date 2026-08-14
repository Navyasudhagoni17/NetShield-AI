from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict


# ---------- Auth ----------
class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    team: Optional[str] = "SOC Team"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    email: EmailStr
    role: str
    team: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Traffic ----------
class TrafficIn(BaseModel):
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: str
    duration: float = 0.0
    src_bytes: float = 0.0
    dst_bytes: float = 0.0
    packet_count: float = 0.0
    flow_rate: float = 0.0
    count: float = 0.0
    srv_count: float = 0.0
    error_rate: float = 0.0


class TrafficOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    timestamp: datetime
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: str
    duration: float
    src_bytes: float
    dst_bytes: float
    packet_count: float
    is_anomaly: bool
    anomaly_score: float
    predicted_attack_type: str
    attack_confidence: float
    risk_score: float


class SimulateRequest(BaseModel):
    count: int = 25
    attack_ratio: float = 0.3  # fraction that should be malicious-like traffic


# ---------- Alerts ----------
class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: Optional[str]
    attack_type: str
    severity: str
    status: str
    risk_score: float
    src_ip: Optional[str]
    dst_ip: Optional[str]
    created_at: datetime
    updated_at: datetime


class AlertUpdate(BaseModel):
    status: Optional[str] = None
    severity: Optional[str] = None


# ---------- Dashboard ----------
class SeverityBreakdown(BaseModel):
    low: int
    medium: int
    high: int
    critical: int


class AttackTypeCount(BaseModel):
    attack_type: str
    count: int


class TimeseriesPoint(BaseModel):
    label: str
    total: int
    anomalies: int


class DashboardSummary(BaseModel):
    total_traffic: int
    total_anomalies: int
    total_alerts_open: int
    detection_rate: float
    severity_breakdown: SeverityBreakdown
    top_attack_types: List[AttackTypeCount]
    timeseries: List[TimeseriesPoint]
    avg_risk_score: float
