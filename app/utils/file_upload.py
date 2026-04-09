import os
import shutil
from uuid import uuid4
from fastapi import UploadFile

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
UPLOAD_DIR = "app/static/uploads"


def save_image(file: UploadFile):

    if not file:
        return None, "Image is required."

    filename = file.filename
    ext = filename.split(".")[-1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        return None, "Only PNG, JPG, and JPEG files are allowed."

    # Create upload folder if not exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    unique_name = f"{uuid4().hex}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return f"/static/uploads/{unique_name}", None
