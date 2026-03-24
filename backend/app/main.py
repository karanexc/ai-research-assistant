from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import engine, get_db
from . import models, routers

# Create tables (if not already created)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Research Assistant", version="1.0.0")

# CORS - allow frontend to call API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(routers.auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(routers.documents.router, prefix="/api/documents", tags=["documents"])
app.include_router(routers.chat.router, prefix="/api/chat", tags=["chat"])

@app.get("/")
def root():
    return {"message": "AI Research Assistant API", "status": "running"}

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": str(e)}