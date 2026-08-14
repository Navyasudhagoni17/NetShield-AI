from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app import models, schemas
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/alerts", tags=["Alert Management"])


@router.get("/", response_model=List[schemas.AlertOut])
def list_alerts(
    severity: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = Query(100, le=500),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    q = db.query(models.Alert)
    if severity:
        q = q.filter(models.Alert.severity == severity)
    if status:
        q = q.filter(models.Alert.status == status)
    return q.order_by(desc(models.Alert.created_at)).limit(limit).all()


@router.patch("/{alert_id}", response_model=schemas.AlertOut)
def update_alert(alert_id: int, payload: schemas.AlertUpdate, db: Session = Depends(get_db),
                  current_user: models.User = Depends(get_current_user)):
    alert = db.query(models.Alert).filter(models.Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    if payload.status:
        alert.status = payload.status
    if payload.severity:
        alert.severity = payload.severity

    db.add(models.AuditLog(
        user_id=current_user.id,
        action="alert_update",
        detail=f"Alert #{alert_id} -> status={payload.status}, severity={payload.severity}",
    ))
    db.commit()
    db.refresh(alert)
    return alert
