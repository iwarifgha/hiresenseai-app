from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.modules.auth.model import (
    RegisterRequest,
    UserResponse,
    LoginRequest,
    LoginResponse,
)
from app.modules.auth import service

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"],
)


@router.post("/register", response_model=UserResponse, status_code=201)
def register(
    user_data: RegisterRequest,
    db: Session = Depends(get_db),
):
    return service.register_user(db, user_data)


@router.post("/login", response_model=LoginResponse)
def login(
    user_data: LoginRequest,
    db: Session = Depends(get_db),
):
    return service.authenticate_user(
        db,
        email=user_data.email,
        password=user_data.password,
    )
