from datetime import datetime, timedelta
from collections import OrderedDict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/dashboard", tags=["Analytics Dashboard"])


@router.get("/summary", response_model=schemas.DashboardSummary)
def summary(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    total_traffic = db.query(models.TrafficRecord).count()
    total_anomalies = db.query(models.TrafficRecord).filter(models.TrafficRecord.is_anomaly.is_(True)).count()
    total_alerts_open = db.query(models.Alert).filter(models.Alert.status == models.AlertStatus.open).count()
    detection_rate = round((total_anomalies / total_traffic) * 100, 2) if total_traffic else 0.0

    severity_counts = {s.value: 0 for s in models.Severity}
    for severity, count in db.query(models.Alert.severity, func.count(models.Alert.id)).group_by(models.Alert.severity):
        severity_counts[severity.value if hasattr(severity, "value") else severity] = count

    attack_rows = (
        db.query(models.TrafficRecord.predicted_attack_type, func.count(models.TrafficRecord.id))
        .filter(models.TrafficRecord.predicted_attack_type != "Normal")
        .group_by(models.TrafficRecord.predicted_attack_type)
        .order_by(func.count(models.TrafficRecord.id).desc())
        .limit(6)
        .all()
    )
    top_attack_types = [schemas.AttackTypeCount(attack_type=a, count=c) for a, c in attack_rows]

    # Simple hour-bucketed timeseries over the last 12 "buckets" of ingested data
    recent = (
        db.query(models.TrafficRecord)
        .order_by(models.TrafficRecord.timestamp.desc())
        .limit(500)
        .all()
    )
    recent = list(reversed(recent))
    bucket_size = max(1, len(recent) // 12) if recent else 1
    buckets = OrderedDict()
    for i, rec in enumerate(recent):
        bucket_idx = i // bucket_size
        label = f"batch {bucket_idx + 1}"
        if label not in buckets:
            buckets[label] = {"total": 0, "anomalies": 0}
        buckets[label]["total"] += 1
        if rec.is_anomaly:
            buckets[label]["anomalies"] += 1

    timeseries = [
        schemas.TimeseriesPoint(label=label, total=v["total"], anomalies=v["anomalies"])
        for label, v in list(buckets.items())[-12:]
    ]

    avg_risk = db.query(func.avg(models.TrafficRecord.risk_score)).scalar() or 0.0

    return schemas.DashboardSummary(
        total_traffic=total_traffic,
        total_anomalies=total_anomalies,
        total_alerts_open=total_alerts_open,
        detection_rate=detection_rate,
        severity_breakdown=schemas.SeverityBreakdown(**severity_counts),
        top_attack_types=top_attack_types,
        timeseries=timeseries,
        avg_risk_score=round(float(avg_risk), 2),
    )
