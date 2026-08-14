import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base


class UserRole(str, enum.Enum):
    admin = "admin"
    analyst = "analyst"


class Severity(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class AlertStatus(str, enum.Enum):
    open = "open"
    investigating = "investigating"
    resolved = "resolved"
    dismissed = "dismissed"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.analyst, nullable=False)
    team = Column(String, default="SOC Team")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    audit_logs = relationship("AuditLog", back_populates="user")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)
    detail = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")


class TrafficRecord(Base):
    """
    Stores network flow / packet-derived features.
    Schema is inspired by the CICIDS2017 / UNSW-NB15 feature style referenced
    in the project brief (flow duration, byte counts, connection counts, etc.)
    """
    __tablename__ = "traffic_records"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    src_ip = Column(String, nullable=False)
    dst_ip = Column(String, nullable=False)
    src_port = Column(Integer)
    dst_port = Column(Integer)
    protocol = Column(String)  # TCP / UDP / ICMP

    duration = Column(Float, default=0.0)
    src_bytes = Column(Float, default=0.0)
    dst_bytes = Column(Float, default=0.0)
    packet_count = Column(Float, default=0.0)
    flow_rate = Column(Float, default=0.0)
    count = Column(Float, default=0.0)       # connections to same host in window
    srv_count = Column(Float, default=0.0)   # connections to same service in window
    error_rate = Column(Float, default=0.0)

    # ML output
    is_anomaly = Column(Boolean, default=False)
    anomaly_score = Column(Float, default=0.0)
    predicted_attack_type = Column(String, default="Normal")
    attack_confidence = Column(Float, default=0.0)
    risk_score = Column(Float, default=0.0)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    traffic_id = Column(Integer, ForeignKey("traffic_records.id"), nullable=True)

    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    attack_type = Column(String, default="Unknown")
    severity = Column(Enum(Severity), default=Severity.low)
    status = Column(Enum(AlertStatus), default=AlertStatus.open)
    risk_score = Column(Float, default=0.0)
    src_ip = Column(String, nullable=True)
    dst_ip = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    traffic = relationship("TrafficRecord")
