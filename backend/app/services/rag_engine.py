import os
import numpy as np
from openai import OpenAI
from sqlalchemy.orm import Session
from .. import models
from .embeddings import generate_embedding

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def find_similar_documents(query: str, user_id: int, db: Session, limit: int = 3):
    """Find documents similar to the query using vector similarity"""
    
    # Get all documents for the user
    docs = db.query(models.Document).filter(
        models.Document.user_id == user_id
    ).all()
    
    if not docs:
        return []
    
    # Generate embedding for the query
    query_embedding = generate_embedding(query)
    
    # If embedding is zero vector (API failed), return recent documents
    if np.all(np.array(query_embedding) == 0):
        return docs[:limit]
    
    # Calculate cosine similarity for each document
    similar_docs = []
    for doc in docs:
        if doc.embedding is not None:
            doc_embedding = np.array(doc.embedding)
            query_vec = np.array(query_embedding)
            
            # Calculate cosine similarity
            dot_product = np.dot(query_vec, doc_embedding)
            norm_query = np.linalg.norm(query_vec)
            norm_doc = np.linalg.norm(doc_embedding)
            
            if norm_query > 0 and norm_doc > 0:
                similarity = dot_product / (norm_query * norm_doc)
            else:
                similarity = 0
            
            similar_docs.append((doc, similarity))
    
    # Sort by similarity and return top N
    similar_docs.sort(key=lambda x: x[1], reverse=True)
    return [doc for doc, _ in similar_docs[:limit]]

def generate_rag_response(query: str, user_id: int, db: Session) -> str:
    """Generate a response using RAG — retrieve relevant documents and augment the prompt"""
    
    similar_docs = find_similar_documents(query, user_id, db)
    
    if not similar_docs:
        return "I couldn't find any relevant documents in your library to answer that question. Please add some content first."
    
    # Build context from retrieved documents
    context_parts = []
    for doc in similar_docs:
        context_parts.append(f"Title: {doc.title}\nContent: {doc.content[:1500]}")
    
    context = "\n\n---\n\n".join(context_parts)
    
    # Generate response with context
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a research assistant. Answer questions based ONLY on the provided context. If the answer isn't in the context, say 'I don't have information about that in your documents.'"},
                {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"}
            ],
            temperature=0.5,
            max_tokens=500
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"OpenAI API error: {e}")
        # Fallback response if API fails
        return f"Based on your documents:\n\n{context[:500]}\n\n(This is a fallback response. OpenAI API error: {e})"