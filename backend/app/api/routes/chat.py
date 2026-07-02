"""
Chat API endpoints with streaming support.
"""

import uuid
import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.schemas.schemas import ChatRequest, ChatResponse
from app.chains.chat_agent import get_chat_agent

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """Send a message and get a response from the DevOps assistant."""
    try:
        agent = get_chat_agent()
        session_id = request.session_id or str(uuid.uuid4())

        response = await agent.chat(request.message, session_id)

        return ChatResponse(
            response=response,
            session_id=session_id,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@router.post("/stream")
async def stream_message(request: ChatRequest):
    """Stream a response from the DevOps assistant using Server-Sent Events."""
    agent = get_chat_agent()
    session_id = request.session_id or str(uuid.uuid4())

    async def event_generator():
        try:
            # Send session_id first
            yield f"data: {json.dumps({'type': 'session', 'session_id': session_id})}\n\n"

            async for chunk in agent.chat_stream(request.message, session_id):
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"

            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.delete("/{session_id}")
async def clear_session(session_id: str):
    """Clear chat history for a session."""
    agent = get_chat_agent()
    agent.clear_session(session_id)
    return {"message": f"Session {session_id} cleared"}
