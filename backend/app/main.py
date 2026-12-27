
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.chat import router as chat_router


app = FastAPI(
    title="FinBase AI API",
    description=(
        "Financial customer-support assistant "
        "powered by document-grounded RAG."
    ),
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(chat_router)


@app.get("/")
def root():
    return {
        "message": "FinBase AI API is running",
        "status": "running"
    }


@app.get("/api/health")
def health():
    from app.services.vector_store_service import get_collection

    try:
        collection = get_collection()
        database_count = collection.count()

        return {
            "status": "healthy",
            "vector_database": "connected",
            "document_chunks": database_count
        }

    except Exception:
        return {
            "status": "degraded",
            "vector_database": "unavailable",
            "document_chunks": 0
        }
