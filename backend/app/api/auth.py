from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import get_session
from app.models.user import User, UserCreate, UserRead
from app.auth import get_current_user
from typing import Optional, Dict, Any
import uuid
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from app.config import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration
# Using settings from config instead of hardcoded values
ACCESS_TOKEN_EXPIRE_MINUTES = 30

router = APIRouter()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

async def authenticate_user(session: AsyncSession, username: str, password: str) -> Optional[User]:
    statement = select(User).where(User.username == username)
    result = await session.execute(statement)
    user = result.scalar_one_or_none()
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

async def authenticate_user_by_email_or_username(session: AsyncSession, identifier: str, password: str) -> Optional[User]:
    # Try to authenticate by username first
    user = await authenticate_user(session, identifier, password)
    if user:
        return user

    # If not found by username, try by email
    statement = select(User).where(User.email == identifier)
    result = await session.execute(statement)
    user = result.scalar_one_or_none()
    if user and verify_password(password, user.hashed_password):
        return user

    return None

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return encoded_jwt

@router.post("/register", response_model=UserRead)
async def register_user(user: UserCreate, session: AsyncSession = Depends(get_session)):
    # Check if user already exists
    existing_user_statement = select(User).where(User.email == user.email)
    result = await session.execute(existing_user_statement)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    existing_username_statement = select(User).where(User.username == user.username)
    result_username = await session.execute(existing_username_statement)
    existing_username = result_username.scalar_one_or_none()

    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )

    # Hash the password
    hashed_password = get_password_hash(user.password)

    # Create the user
    db_user = User(
        email=user.email,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        hashed_password=hashed_password
    )

    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)

    return db_user

@router.post("/login")
async def login_user(form_data: OAuth2PasswordRequestForm = Depends(), session: AsyncSession = Depends(get_session)):
    user = await authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": str(user.id),
        "username": user.username
    }

@router.post("/register_simple")
async def register_simple(username: str, password: str, email: str = "", session: AsyncSession = Depends(get_session)):
    # If email is not provided, use the username as email
    if not email:
        email = f"{username}@example.com"

    # Check if user already exists with this username
    existing_user_by_username_statement = select(User).where(User.username == username)
    result = await session.execute(existing_user_by_username_statement)
    existing_user_by_username = result.scalar_one_or_none()

    if existing_user_by_username:
        return {
            "success": False,
            "message": "Username already taken"
        }

    # Check if user already exists with this email
    existing_user_by_email_statement = select(User).where(User.email == email)
    result = await session.execute(existing_user_by_email_statement)
    existing_user_by_email = result.scalar_one_or_none()

    if existing_user_by_email:
        return {
            "success": False,
            "message": "Email already registered"
        }

    # Hash the password
    hashed_password = get_password_hash(password)

    # Create the user with random UUID
    db_user = User(
        username=username,
        email=email,
        first_name=username,
        last_name="",
        hashed_password=hashed_password
    )

    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)

    # Generate access token for the newly registered user
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(db_user.id)}, expires_delta=access_token_expires
    )

    return {
        "success": True,
        "message": "User registered successfully",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": str(db_user.id),
        "username": db_user.username
    }

@router.post("/login_simple")
async def login_simple(username: str, password: str, session: AsyncSession = Depends(get_session)):
    user = await authenticate_user_by_email_or_username(session, username, password)
    if not user:
        return {
            "success": False,
            "message": "Incorrect username or password"
        }

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )

    return {
        "success": True,
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": str(user.id),
        "username": user.username
    }

@router.get("/profile", response_model=UserRead)
async def read_profile(current_user: User = Depends(get_current_user)):
    return current_user