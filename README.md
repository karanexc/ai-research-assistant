# 🚀 AI Research Assistant
### End-to-End GenAI Platform • RAG • FastAPI • pgvector • OpenAI • Streamlit • Docker

---

## 📌 Overview
An end-to-end AI-powered research platform that enables users to upload documents, generate summaries, and interact with them using Retrieval-Augmented Generation (RAG).

---

## ✨ Features
- 🔐 JWT-based authentication (login/register)
- 📄 Document ingestion (text or URL)
- 🤖 AI-powered summarization
- 🔎 Semantic search using pgvector embeddings
- 💬 Context-aware RAG chat system
- 🐳 Fully dockerized setup

---

## 🛠️ Tech Stack
| Layer        | Technology |
|-------------|------------|
| Backend     | FastAPI, Python 3.11 |
| Frontend    | Streamlit |
| Database    | PostgreSQL 16 + pgvector |
| Auth        | JWT, passlib |
| AI Models   | OpenAI GPT-3.5 Turbo, text-embedding-ada-002 |
| RAG         | Vector similarity search (cosine distance) |
| Deployment  | Docker, Docker Compose |

---

## ⚡ Quick Start

### 1. Clone the repository
```
git clone https://github.com/karanexc/ai-research-assistant.git  
cd ai-research-assistant
```


### 2. Setup environment
```
cp .env.example .env  
```


Edit `.env`:

```
OPENAI_API_KEY=your_openai_api_key_here  
SECRET_KEY=your-secret-key-for-jwt  
```


### 3. Run with Docker
```
docker compose up --build  
```

### 4. Access
```
Frontend → http://localhost:8501  
Backend → http://localhost:8000/docs
```

---

## 🔁 How It Works

### Document Pipeline
```Input → Chunking → Embeddings → Stored in PostgreSQL (pgvector)```

### RAG Pipeline
```Query → Embedding → Similarity Search → Context → GPT → Answer```

---

## 📁 Project Structure

    ai-research-assistant/
    ├── backend/
    │   ├── app/
    │   │   ├── main.py
    │   │   ├── models.py
    │   │   ├── schemas.py
    │   │   ├── database.py
    │   │   ├── auth.py
    │   │   ├── routers/
    │   │   │   ├── auth.py
    │   │   │   ├── documents.py
    │   │   │   └── chat.py
    │   │   └── services/
    │   │       ├── summarizer.py
    │   │       ├── embeddings.py
    │   │       └── rag_engine.py
    │   ├── requirements.txt
    │   ├── Dockerfile
    │   └── .env
    ├── frontend/
    │   ├── streamlit_app.py
    │   ├── requirements.txt
    │   └── Dockerfile
    ├── docker-compose.yml
    └── README.md

---

## 🔌 API Endpoints

- **POST** `/api/auth/register` → Register user  
- **POST** `/api/auth/login` → Login  
- **GET** `/api/documents/` → List documents  
- **POST** `/api/documents/` → Add document  
- **DELETE** `/api/documents/{id}` → Delete document  
- **POST** `/api/chat/` → RAG Q&A  

---

## 🐳 Services

- **PostgreSQL** → `5433`  
- **Backend API** → `8000`  
- **Frontend (Streamlit)** → `8501`  
---

## 👨‍💻 Author
Karan Mhaswadkar  
GitHub: https://github.com/karanexc  
LinkedIn: https://linkedin.com/in/karan-exc  

---

## 📄 License
MIT License
