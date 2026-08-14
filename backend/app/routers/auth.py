from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import hash_password, verify_password, create_access_token, get_current_user
from app.database import get_db

router = APIRouter(prefix="/auth", tags=["User Management"])


@router.post("/register", response_model=schemas.Token)
def register(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists")

    # First registered user becomes admin; everyone else is an analyst by default.
    is_first_user = db.query(models.User).count() == 0
    user = models.User(
        full_name=payload.full_name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=models.UserRole.admin if is_first_user else models.UserRole.analyst,
        team=payload.team or "SOC Team",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    db.add(models.AuditLog(user_id=user.id, action="register", detail=f"Account created ({user.role.value})"))
    db.commit()

    token = create_access_token({"sub": user.email})
    return schemas.Token(access_token=token, user=schemas.UserOut.model_validate(user))


@router.post("/login", response_model=schemas.Token)
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    db.add(models.AuditLog(user_id=user.id, action="login", detail="Security analyst login"))
    db.commit()

    token = create_access_token({"sub": user.email})
    return schemas.Token(access_token=token, user=schemas.UserOut.model_validate(user))


@router.get("/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user
