import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_embedding(text: str) -> list:
    """Generate embedding using OpenAI's embedding model"""
    try:
        response = client.embeddings.create(
            model="text-embedding-ada-002",
            input=text[:8000]  # Truncate to fit token limit
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Embedding error: {e}")
        return [0.0] * 1536  # Return zero vector on error