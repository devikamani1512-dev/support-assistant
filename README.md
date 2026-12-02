# ShopEase Customer Support Assistant

**Live demo:** https://support-assistant-s83z.onrender.com/app
**API docs:** https://support-assistant-s83z.onrender.com/docs

> Note: Hosted on a free plan, so the first request may take 30-60 seconds to wake up, and saved data can reset when the service restarts.

RAG-based support chatbot with user auth and per-user chat history.

## Features
- FastAPI backend, JWT register/login
- RAG over product docs (ChromaDB) with source citation
- Groq LLM (openai/gpt-oss-120b)
- Chat history saved per user (SQLite)
- Simple chat frontend at /app, API docs at /docs

## Run locally
1. python -m venv venv, then activate it
2. pip install -r requirements.txt
3. Create .env with SECRET_KEY and GROQ_API_KEY
4. python rag.py   (ingest docs)
5. uvicorn main:app --reload
6. Open http://127.0.0.1:8000/app

## API
- POST /register
- POST /login
- GET /me
- POST /chat
- GET /history