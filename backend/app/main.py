from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import todos, auth, ai_chat, conversations
from app.models import user, todo, conversation, message  # Import models to create tables
from sqlmodel.ext.asyncio.session import AsyncSession

app = FastAPI(
    title="Todo App API",
    description="API for the Todo App with AI integration",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Allow frontend origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(todos.router, prefix="/api/v1/todos", tags=["todos"])
app.include_router(ai_chat.router, prefix="/api/v1/ai", tags=["ai"])
app.include_router(conversations.router, prefix="/api/v1/conversations", tags=["conversations"])

# Add the simple auth endpoints at the root level for frontend compatibility
from app.api.auth import login_simple, register_simple
from app.database import get_session
from fastapi import Depends, Form
from typing import Optional

# Define request models for JSON handling
from pydantic import BaseModel

class LoginRequest(BaseModel):
    username: str
    password: str

class RegisterRequest(BaseModel):
    username: str
    password: str
    email: Optional[str] = ""

@app.post("/auth/login", tags=["auth"])
async def auth_login(request: LoginRequest, session: AsyncSession = Depends(get_session)):
    return await login_simple(request.username, request.password, session)

@app.post("/auth/register", tags=["auth"])
async def auth_register(request: RegisterRequest, session: AsyncSession = Depends(get_session)):
    return await register_simple(request.username, request.password, request.email, session)

# Add direct routes for frontend compatibility
@app.post("/login_simple")
async def root_login_simple(username: str = Form(...), password: str = Form(...), session: AsyncSession = Depends(get_session)):
    return await login_simple(username, password, session)

@app.post("/register_simple")
async def root_register_simple(username: str = Form(...), password: str = Form(...), email: str = Form("") , session: AsyncSession = Depends(get_session)):
    return await register_simple(username, password, email, session)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo App API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}