from fastapi import FastAPI,HTTPException
from schemas import UserSchema
from users import router as users_router
import models
import auth
from database import engine

models.Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="FastAPI tutorial",
    description="FastAPI tutorial"
)
app.include_router(auth.router)
app.include_router(users_router)

users = []

@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Welcome to FastAPI"
    }

@app.get("/users")
def get_users(): 
    return users


@app.get("/users/{user_id}")
def get_user(user_id:int):
    for user in users:
        if user["id"] == user_id:
            return user
    raise HTTPException(
        status_code=404,
        detail="User not found"
    )

@app.post("/users")
def create_user(user:UserSchema):
   
   user_id=len(users)+1 
   users.append({
    "id":user_id,
    "name":user.name,
    "email":user.email,
    "password":user.password
   })
   return {
        "status": "success",
        "message": "User created successfully",
        "data": user
    }
   
@app.delete("/users/{user_id}")
def delete_user(user_id:int):
    for index, user in enumerate(users):
        if user.get("id") == user_id:
            users.pop(index)
            return {
                "status": "success",
                "message": "User deleted successfully"
            }
    raise HTTPException(
        status_code=404,
        detail="User not found"
    )
   
@app.put("/users/{user_id}")
def update_user(user_id: int, user: UserSchema):

    for index, existing_user in enumerate(users):
        if existing_user.get("id") == user_id:

            users[index].update(user.model_dump())

            return {
                "status": "success",
                "message": "User updated successfully",
                "data": users[index]
            }

    raise HTTPException(
        status_code=404,
        detail="User not found"
    )
       
    
