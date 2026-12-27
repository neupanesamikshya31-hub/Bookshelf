
from fastapi import FastAPI, Form, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from starlette.requests import Request
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from database import engine, Base, SessionLocal
from models import User


# Create database tables
Base.metadata.create_all(bind=engine)


# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# Database connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# FastAPI application
app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


# Landing page
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# Dashboard page
@app.get("/dashboard")
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html"
    )


# Signup page
@app.get("/signup")
def signup(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="signup.html"
    )


# Login page
@app.get("/login")
def login(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


# Create new user
@app.post("/signup")
def create_user(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):

    # Check if email already exists
    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered!"
        )

    # Hash password
    hashed_password = pwd_context.hash(password)

    # Create new user
    new_user = User(
        name=name,
        email=email,
        password=hashed_password
    )

    db.add(new_user)
    db.commit()

    # Redirect to dashboard
    return RedirectResponse(
        url="/dashboard",
        status_code=303
    )


# Login existing user
@app.post("/login")
def login_user(
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):

    # Find user by email
    user = db.query(User).filter(User.email == email).first()

    # Check email and password
    if not user or not pwd_context.verify(password, user.password):
        raise HTTPException(
            status_code=400,
            detail="Invalid email or password!"
        )

    # Redirect to dashboard
    return RedirectResponse(
        url="/dashboard",
        status_code=303
    )
