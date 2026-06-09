from pydantic import BaseModel,EmailStr,Field
from typing import Optional
class UserSchema(BaseModel):
    id:int
    name:str
    email:EmailStr
    password:str

class CreateUserRequest(BaseModel):
    username: str =Field(...,min_length=3,max_length=10)
    email:str =Field(...,min_length=3,max_length=150)
    password:str = Field(..., min_length=8, max_length=128)
    phone_number:str=Field(...,min_length=10,max_length=10)
    first_name:str =Field(...,min_length=3,max_length=10)
    last_name:str =Field(...,min_length=3,max_length=10)
    role:str=Field(...,min_length=3,max_length=10)

class UpdateUserRequest(BaseModel):
    first_name:   Optional[str] = Field(None, min_length=3, max_length=200)
    last_name:    Optional[str] = Field(None, min_length=3, max_length=200)
    email:        Optional[str] = Field(None, max_length=255)
    phone_number: Optional[str] = Field(None, min_length=10, max_length=10)

class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password:     str = Field(min_length=8)

class Token(BaseModel):
    access_token: str
    token_type:   str