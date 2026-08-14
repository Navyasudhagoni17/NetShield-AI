from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db
from app.ml.inference import score_traffic, severity_from_risk
from app.data.generate_synthetic_traffic import generate_live_batch, FEATURE_COLUMNS

router = APIRouter(prefix="/traffic", tags=["Network Monitoring"])


def _process_and_store(db: Session, record_in: dict) -> models.TrafficRecord:
    features = {col: record_in.get(col, 0.0) for col in FEATURE_COLUMNS}
    result = score_traffic(features)

    record = models.TrafficRecord(
        src_ip=record_in["src_ip"],
        dst_ip=record_in["dst_ip"],
        src_port=int(record_in.get("src_port", 0)),
        dst_port=int(record_in.get("dst_port", 0)),
        protocol=record_in.get("protocol", "TCP"),
        duration=features["duration"],
        src_bytes=features["src_bytes"],
        dst_bytes=features["dst_bytes"],
        packet_count=features["packet_count"],
        flow_rate=features["flow_rate"],
        count=features["count"],
        srv_count=features["srv_count"],
        error_rate=features["error_rate"],
        is_anomaly=result["is_anomaly"],
        anomaly_score=result["anomaly_score"],
        predicted_attack_type=result["predicted_attack_type"],
        attack_confidence=result["attack_confidence"],
        risk_score=result["risk_score"],
    )
    db.add(record)
    db.flush()  # get record.id without committing yet

    if result["is_anomaly"] and result["predicted_attack_type"] != "Normal":
        severity = severity_from_risk(result["risk_score"])
        alert = models.Alert(
            traffic_id=record.id,
            title=f"{result['predicted_attack_type']} activity detected from {record_in['src_ip']}",
            description=(
                f"Flow to {record_in['dst_ip']}:{record_in.get('dst_port')} classified as "
                f"{result['predicted_attack_type']} with {result['attack_confidence']*100:.1f}% confidence."
            ),
            attack_type=result["predicted_attack_type"],
            severity=severity,
            risk_score=result["risk_score"],
            src_ip=record_in["src_ip"],
            dst_ip=record_in["dst_ip"],
        )
        db.add(alert)

    db.commit()
    db.refresh(record)
    return record


@router.post("/ingest", response_model=schemas.TrafficOut)
def ingest_traffic(payload: schemas.TrafficIn, db: Session = Depends(get_db),
                    current_user: models.User = Depends(get_current_user)):
    record = _process_and_store(db, payload.model_dump())
    return record


@router.post("/simulate", response_model=List[schemas.TrafficOut])
def simulate_traffic(payload: schemas.SimulateRequest, db: Session = Depends(get_db),
                      current_user: models.User = Depends(get_current_user)):
    """
    Mimics a live packet-capture / NetFlow feed (per the brief's Traffic
    Collection module) by generating a batch of realistic flow records and
    running them through the full detection + alerting pipeline.
    """
    batch = generate_live_batch(n=payload.count, attack_ratio=payload.attack_ratio)
    records = []
    for _, row in batch.iterrows():
        records.append(_process_and_store(db, row.to_dict()))
    return records


@router.get("/", response_model=List[schemas.TrafficOut])
def list_traffic(
    limit: int = Query(50, le=500),
    only_anomalies: bool = False,
    protocol: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    q = db.query(models.TrafficRecord)
    if only_anomalies:
        q = q.filter(models.TrafficRecord.is_anomaly.is_(True))
    if protocol:
        q = q.filter(models.TrafficRecord.protocol == protocol)
    return q.order_by(desc(models.TrafficRecord.timestamp)).limit(limit).all()
