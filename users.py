from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated
from starlette import status
from passlib.context import CryptContext
import re
from database import get_db
from models import Users
from schemas import CreateUserRequest,UpdateUserRequest,ChangePasswordRequest
from auth import get_current_user

router = APIRouter(prefix='/users', tags=['users'])

db_dependency   = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict,    Depends(get_current_user)]
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")



def validate_password(password: str):
    if len(password) < 8:
        raise HTTPException(400, "Password must be at least 8 characters")
    if not re.search(r"[A-Z]", password):
        raise HTTPException(400, "Password must have an uppercase letter")
    if not re.search(r"[a-z]", password):
        raise HTTPException(400, "Password must have a lowercase letter")
    if not re.search(r"[0-9]", password):
        raise HTTPException(400, "Password must have a number")
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        raise HTTPException(400, "Password must have a special character")

# ─────────────────────────────────────────────────────────────────
# 1. CREATE USER  →  POST /users/
# ─────────────────────────────────────────────────────────────────
@router.post("/create-user",status_code=status.HTTP_201_CREATED)
async def create_user(user:CreateUserRequest,db:db_dependency):
    if db.query(Users).filter(Users.username == user.username).first() is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
    if db.query(Users).filter(Users.email == user.email).first() is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

    validate_password(user.password)

    new_user=Users(
        username=user.username,
        email=user.email,
        hashed_password=pwd_context.hash(user.password),
        first_name=user.first_name,
        last_name=user.last_name,
        role=user.role,
        phone_number=user.phone_number
    )
    db.add(new_user)
    db.commit()

    return {
        "message": "User created successfully"
    }

# ─────────────────────────────────────────────────────────────────
# 2. LIST ALL USERS  →  GET /users/   (admin only)
# ─────────────────────────────────────────────────────────────────

@router.get("/",status_code=status.HTTP_200_OK)
async def get_all_users(db:db_dependency,current_user:user_dependency):
    if current_user.get('role') != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only admins can access this endpoint")
    users=db.query(Users).all()
    if users is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No users found")
    return users

@router.get('/me',status_code=status.HTTP_200_OK)
async def get_my_profile(db:db_dependency,current_user:user_dependency):
    user=db.query(Users).filter(Users.id == current_user.get('id')).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@router.put('/me',status_code=status.HTTP_200_OK)
async def update_my_profile(db:db_dependency,current_user:user_dependency,user:UpdateUserRequest):
    db_user = db.query(Users).filter(Users.id == current_user.get('id')).first()
    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.first_name is not None:
        db_user.first_name = user.first_name
    if user.last_name is not None:
        db_user.last_name = user.last_name
    if user.phone_number is not None:
        db_user.phone_number = user.phone_number
    if user.email is not None:
        db_user.email = user.email
    db.add(db_user)
    db.commit()
    return {
        "message": "User updated successfully"
    }
@router.put('/me/password',status_code=status.HTTP_200_OK)
async def update_my_password(db:db_dependency,current_user:user_dependency,user:ChangePasswordRequest):
    db_user = db.query(Users).filter(Users.id == current_user.get('id')).first()
    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if not pwd_context.verify(user.current_password, db_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Incorrect current password")
    if user.current_password == user.new_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password cannot be same as current password")
    validate_password(user.new_password)
    db_user.hashed_password = pwd_context.hash(user.new_password)
    db.add(db_user)
    db.commit()
    return {
        "message": "Password changed successfully"
    }


@router.delete('/me/{user_id}',status_code=status.HTTP_200_OK)
async def delete_my_profile(db:db_dependency,current_user:user_dependency,user_id:int):
    db_user = db.query(Users).filter(Users.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    db.delete(db_user)
    db.commit()
    return {
        "message": "User deleted successfully"
    }  
    
    
