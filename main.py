from typing import Union

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def verify_token(token: str = Depends(oauth2_scheme)):
    if token != "mysecrettoken":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token

# ✅ บังคับตรวจ token ทุก endpoint
app = FastAPI()

class Item(BaseModel):
    name: str
    price: float
    is_offer: Union[bool, None] = None


# ❗ ยกเว้น /token ไม่ให้ตรวจ token
@app.post("/token", dependencies=[])
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if form_data.username != "admin" or form_data.password != "1234":
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    return {"access_token": "mysecrettoken", "token_type": "bearer"}

@app.get("/public")
def public():  # ❗ ตอนนี้ public ก็ต้องมี token เช่นกัน
    return {"message": "Anyone can access this"}

@app.get("/secure-data")
def secure_data(token: str = Depends(verify_token)):
    return {"data": "This is protected data!"}

@app.get("/items")
def get_items(token: str = Depends(verify_token)):
    return {"message": "Access granted!", "items": [1, 2, 3]}

@app.get("/")
def read_root(token: str = Depends(verify_token)):
    return {"Hello": "World"}

@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None, token: str = Depends(verify_token)):
    return {"item_id": item_id, "q": q}

@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item, token: str = Depends(verify_token)):
    return {"item_id": item_id, "item": item}

@app.post("/items/")
def create_item(item: Item, token: str = Depends(verify_token)):
    return {"item_id": 1, "item": item}

@app.delete("/items/{item_id}")
def delete_item(item_id: int, token: str = Depends(verify_token)):
    return {"item_id": item_id, "status": "deleted"}

@app.patch("/items/{item_id}")
def patch_item(item_id: int, item: Item, token: str = Depends(verify_token)):
    return {"item_id": item_id, "item": item}
