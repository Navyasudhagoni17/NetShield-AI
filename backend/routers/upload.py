from fastapi import APIRouter, UploadFile, File
import os
import shutil

from services.dataset_service import get_dataset_info

router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)

UPLOAD_DIR = "dataset"

os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/")
async def upload_dataset(file: UploadFile = File(...)):

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    info = get_dataset_info(file.filename)

    return {
        "message": "Dataset uploaded successfully",
        "dataset": info
    }