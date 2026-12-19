from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.modules.auth.schema import User
from app.modules.auth.model import RegisterRequest
from app.shared_util.security import hash_password, verify_password
from app.shared_util.token import create_access_token


def register_user(db: Session, user_data: RegisterRequest):
    # 1. Check if email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered",
        )

    # 2. Hash password
    hashed_password = hash_password(user_data.password)

    # 3. Create user
    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        password_hash=hashed_password,
        role="recruiter",
    )

    # 4. Save to database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


def authenticate_user(db: Session, email: str, password: str):
    # 1. Find user
    user = db.query(User).filter(User.email == email).first()

    # 2. Verify credentials
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # 3. Generate token
    access_token = create_access_token(str(user.id))

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }
