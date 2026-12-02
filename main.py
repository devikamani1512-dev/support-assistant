from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy.orm import Session
import models
from database import engine, get_db
from auth import hash_password, verify_password, create_token, get_current_user
from rag import ask
from fastapi.responses import FileResponse

models.Base.metadata.create_all(bind=engine)
from rag import ingest_docs
ingest_docs()

app = FastAPI(title="Customer Support Assistant")

class UserIn(BaseModel):
    username: str
    password: str
class ChatIn(BaseModel):
    question: str

@app.get("/")
def home():
    return {"message": "Support Assistant API running"}

@app.post("/register")
def register(data: UserIn, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    db.add(models.User(username=data.username, password=hash_password(data.password)))
    db.commit()
    return {"message": "User registered"}

@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form.username).first()
    if not user or not verify_password(form.password, user.password):
        raise HTTPException(status_code=401, detail="Wrong username or password")
    return {"access_token": create_token(user.username), "token_type": "bearer"}

@app.get("/me")
def me(user: models.User = Depends(get_current_user)):
    return {"username": user.username}

@app.get("/history")
def history(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    msgs = db.query(models.ChatMessage).filter(models.ChatMessage.user_id == user.id).all()
    return [{"question": m.question, "answer": m.answer, "sources": m.sources} for m in msgs]

@app.post("/chat")
def chat(data: ChatIn, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    answer, sources = ask(data.question)
    db.add(models.ChatMessage(
        user_id=user.id,
        question=data.question,
        answer=answer,
        sources=", ".join(sources),
    ))
    db.commit()
    return {"answer": answer, "sources": sources}

@app.get("/app")
def chat_page():
    return FileResponse("static/index.html")