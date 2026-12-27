
from fastapi import APIRouter, HTTPException

from app.schemas.chat import (
    ChatRequest,
    ChatResponse
)

from app.services.rag_service import (
    generate_rag_answer
)


router = APIRouter(
    prefix="/api",
    tags=["Chat"]
)


@router.post(
    "/chat",
    response_model=ChatResponse
)
def chat(request: ChatRequest):

    try:
        result = generate_rag_answer(
            request.question
        )

        return ChatResponse(
            answer=result["answer"],
            sources=result.get("sources", [])
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception as error:
        print("Chat API error:", error)

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred."
        )
