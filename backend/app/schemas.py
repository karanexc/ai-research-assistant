from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

# User schemas
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

# Document schemas
class DocumentCreate(BaseModel):
    title: str
    content: str
    source_url: Optional[str] = None
    source_type: str = "text"

class DocumentResponse(BaseModel):
    id: int
    title: str
    summary: Optional[str]
    source_url: Optional[str]
    source_type: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class DocumentDetail(DocumentResponse):
    content: str

# Chat schemas
class ChatRequest(BaseModel):
    document_id: int
    message: str

class ChatResponse(BaseModel):
    response: str
    session_id: int