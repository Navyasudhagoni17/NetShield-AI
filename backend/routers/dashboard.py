from fastapi import APIRouter

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

@router.get("/")
def dashboard():
    return {
        "packets": 124500,
        "threats": 18,
        "alerts": 7,
        "risk": "Medium"
    }