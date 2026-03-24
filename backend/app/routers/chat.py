from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import schemas, models, auth
from ..database import get_db
from ..services.rag_engine import generate_rag_response

router = APIRouter()

@router.post("/", response_model=schemas.ChatResponse)
def chat(
    request: schemas.ChatRequest,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Verify document belongs to user
    doc = db.query(models.Document).filter(
        models.Document.id == request.document_id,
        models.Document.user_id == current_user.id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Get or create chat session
    session = db.query(models.ChatSession).filter(
        models.ChatSession.user_id == current_user.id,
        models.ChatSession.document_id == request.document_id
    ).first()
    
    if not session:
        session = models.ChatSession(
            user_id=current_user.id,
            document_id=request.document_id
        )
        db.add(session)
        db.commit()
        db.refresh(session)
    
    # Save user message
    user_msg = models.ChatMessage(
        session_id=session.id,
        role="user",
        content=request.message
    )
    db.add(user_msg)
    db.commit()
    
    # Generate response using RAG over user's documents
    response_text = generate_rag_response(
        query=request.message,
        user_id=current_user.id,
        db=db
    )
    
    # Save assistant response
    assistant_msg = models.ChatMessage(
        session_id=session.id,
        role="assistant",
        content=response_text
    )
    db.add(assistant_msg)
    db.commit()
    
    return schemas.ChatResponse(
        response=response_text,
        session_id=session.id
    )