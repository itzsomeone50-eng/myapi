from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, List

app = FastAPI()

# Fake Users DB
users_db: Dict[str, Dict[str, str]] = {
    "alice": {"password": "123", "role": "admin"},
    "bob": {"password": "456", "role": "user"},
}

# Session store (in-memory)
logged_in_users: Dict[str, str] = {}  # username -> role


class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/login/")
def login(data: LoginRequest):
    if data.username not in users_db or users_db[data.username]["password"] != data.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # save user role in session
    role = users_db[data.username]["role"]
    logged_in_users[data.username] = role
    return {"msg": f"{data.username} logged in", "role": role}

def get_current_role(username: str) -> str:
    if username not in logged_in_users:
        raise HTTPException(status_code=403, detail="Login required")
    return logged_in_users[username]


items: List[Dict] = []

@app.post("/items/")
def create_item(item: Dict, role: str = Depends(get_current_role)):
    if role != "admin":
        raise HTTPException(status_code=403, detail="Admins only can add items")
    for i in items:
        if i["id"] == item["id"]: 
            return {"msg": "Id Already Exist"}
    items.append(item)
    return {"msg": "Item is added", "data": item}


@app.get("/items/")
def list_items(role: str = Depends(get_current_role)):
    return {"msg": f"Items visible to {role}", "data": items}
