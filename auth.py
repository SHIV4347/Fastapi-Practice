from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from typing import Annotated
from datetime import datetime,timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

from schemas import Token
from database import get_db
from models import Users

router=APIRouter(prefix='/auth', tags=['auth'])

#----config------
SECRET_KEY= "#123$5678rdesedrfgh"   #this is simple example 
ALGORITHM="HS256"
TOKEN_EXPIRE_MINUTES=30
oauth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/token')

db_dependency=Annotated[Session,Depends(get_db)]
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def authenticated_user(username:str,password:str,db):
    user=db.query(Users).filter(Users.username == username).first()
    if user is None:
        raise HTTPException(status_code=401,detail="Incorrect username or password")
    if not pwd_context.verify(password,user.hashed_password):
        raise HTTPException(status_code=401,detail="Incorrect username or password")
    return user

def create_access_token(username: str, user_id: int, role: str, expires_delta: timedelta):
    payload = {
        'sub':  username,
        'id':   user_id,
        'role': role,
        'exp':  datetime.utcnow() + expires_delta
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)], db: db_dependency):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username: str=payload.get("sub")
        user_id: int=payload.get("id")
        role: str=payload.get("role")
        if username is None or user_id is None or role is None:
            raise HTTPException(status_code=401,detail="Invalid token")
        return {"username":username,"id":user_id,"role":role}
    except JWTError:
        raise HTTPException(status_code=401,detail="Invalid token")



@router.post('/token',response_model=Token)
async def login_user(form_data: Annotated[OAuth2PasswordRequestForm,Depends()],db:db_dependency):
    user = authenticated_user(form_data.username,form_data.password,db)
    if user is None:
        raise HTTPException(status_code=401,detail="Incorrect username or password")
    access_token = create_access_token(user.username,user.id,user.role,timedelta(minutes=TOKEN_EXPIRE_MINUTES))
    return {"access_token": access_token,"token_type":"bearer"}