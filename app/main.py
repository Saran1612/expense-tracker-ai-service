
from fastapi import FastAPI, HTTPException, Header

from app.config.settings import settings
from app.schemas.chat import ChatRequest, ChatResponse
from app.agents.financial_agent import run_financial_agent



app = FastAPI(
    title=settings.APP_NAME,
    description="Financial AI Agent API",
    version="1.0.0"
)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "expense-ai-service"
    }


@app.post("/api/v1/agent/chat", response_model=ChatResponse)
async def chat(
        request: ChatRequest,
        x_internal_token: str = Header(...)
    ):

    if x_internal_token != settings.NODE_INTERNAL_TOKEN:
        raise HTTPException(
            status_code=401,
            detail="Unauthorized service"
    )

    try:
        history = [
            item.model_dump()
            for item in request.conversation_history
        ]

        reply = await run_financial_agent(
            user_id=request.user_id,
            message=request.message,
            conversation_history=history
        )

        return ChatResponse(reply=reply)
    
    
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to process your request"
        )
