import re
from typing import Optional
from fastapi import UploadFile

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

def validate_user_create(
    name: str,
    email: str,
    password: Optional[str] = None,
    image: Optional[UploadFile] = None,
    
):
    errors = []

    # Name validation
    if not name or not name.strip():
        errors.append("Name field is required!")

    # Email validation
    if not email or not email.strip():
        errors.append("Email field is required!")
    else:
        email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_regex, email):
            errors.append("Invalid email format!")

    # Password validation
    if password and len(password) < 6:
        errors.append("Password must be at least 6 characters long!")
    
    # if not password:
    #     errors.append("Password field is required!")
    # elif len(password) < 6:
    #     errors.append("Password must be at least 6 characters long!")

    # Image validation
    if image:
        if image.filename:
            ext = image.filename.split(".")[-1].lower()
            if ext not in ALLOWED_EXTENSIONS:
                errors.append("Only PNG, JPG and JPEG images are allowed.")
        else:
            errors.append("Image is required.")

    return errors
