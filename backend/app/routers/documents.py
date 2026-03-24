from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import schemas, models, auth
from ..database import get_db
from ..services import summarizer, embeddings

router = APIRouter()

@router.post("/", response_model=schemas.DocumentResponse)
def create_document(
    doc: schemas.DocumentCreate,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    # Generate summary
    summary = summarizer.summarize(doc.content)
    
    # Create document
    db_doc = models.Document(
        title=doc.title,
        content=doc.content,
        summary=summary,
        source_url=doc.source_url,
        source_type=doc.source_type,
        user_id=current_user.id
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    
    # Generate and store embedding
    try:
        embedding = embeddings.generate_embedding(doc.content)
        db_doc.embedding = embedding
        db.commit()
    except Exception as e:
        print(f"Embedding generation failed: {e}")
    
    return db_doc

@router.get("/", response_model=List[schemas.DocumentResponse])
def list_documents(
    skip: int = 0,
    limit: int = 100,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    docs = db.query(models.Document).filter(
        models.Document.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    return docs

@router.get("/{doc_id}", response_model=schemas.DocumentDetail)
def get_document(
    doc_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    doc = db.query(models.Document).filter(
        models.Document.id == doc_id,
        models.Document.user_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@router.delete("/{doc_id}")
def delete_document(
    doc_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    doc = db.query(models.Document).filter(
        models.Document.id == doc_id,
        models.Document.user_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    db.delete(doc)
    db.commit()
    return {"message": "Document deleted"}