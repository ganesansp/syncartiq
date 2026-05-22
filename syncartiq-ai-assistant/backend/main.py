"""main.py — FastAPI gateway for the SyncArtiq AI Assistant."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import AsyncIterator, Optional

from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from google.adk.runners import Runner
from google.genai.types import Content, Part

import config
import session_manager as sm
import observability

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ai_assistant")


@asynccontextmanager
async def lifespan(app: FastAPI):
    observability.setup()
    yield


app = FastAPI(
    title="SyncArtiq AI Assistant",
    version="1.0.0",
    docs_url="/ai/docs",
    redoc_url="/ai/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response models ─────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_id: Optional[str] = None  # Required for anonymous sessions (no auth header)
    source: Optional[str] = None   # 'ecom_chat' | 'ai_chat' — controls post-payment redirect


class SessionResponse(BaseModel):
    session_id: str
    user_id: str


# ── Helpers ───────────────────────────────────────────────────────────────────

def _extract_token(authorization: str) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed Authorization header")
    return authorization.removeprefix("Bearer ").strip()


def _get_user(authorization: str) -> tuple[str, str]:
    """Validate JWT, return (user_id, raw_token)."""
    token = _extract_token(authorization)
    try:
        user_id = sm.get_user_id_from_token(token)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    return user_id, token


async def _stream_agent_response(
    user_id: str,
    token: str,
    session_id: str,
    message: str,
    source: Optional[str] = None,
) -> AsyncIterator[str]:
    """Run the ADK agent and yield SSE-formatted events.

    All exceptions are caught here so they never escape the generator —
    escaping exceptions in StreamingResponse generators create opaque
    ExceptionGroups in Python 3.11+ that hide the real error in the logs.
    """
    from agents.orchestrator import make_orchestrator

    try:
        agent = make_orchestrator(app_user_id=user_id, jwt_token=token, source=source)
        session = await sm.get_or_create_session(user_id, session_id)

        runner = Runner(
            agent=agent,
            app_name=sm.APP_NAME,
            session_service=sm.get_session_service(),
        )

        user_content = Content(role="user", parts=[Part(text=message)])
        final_text = ""

        async with observability.trace_turn(user_id, session_id, message, config.ADK_MODEL, source) as turn:
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session.id,
                new_message=user_content,
            ):
                turn.record_event(event)

                if event.is_final_response():
                    final_text = ""
                    if event.content and event.content.parts:
                        final_text = "".join(
                            p.text for p in event.content.parts if hasattr(p, "text") and p.text
                        )
                    payload = json.dumps({"type": "message", "content": final_text})
                    yield f"data: {payload}\n\n"
                elif hasattr(event, "content") and event.content and event.content.parts:
                    for part in event.content.parts:
                        if hasattr(part, "text") and part.text:
                            payload = json.dumps({"type": "chunk", "content": part.text})
                            yield f"data: {payload}\n\n"

            turn.finish(final_text)

    except Exception as exc:
        logger.exception("Agent error for user=%s session=%s: %s", user_id, session_id, exc)
        error_payload = json.dumps({
            "type": "error",
            "content": f"Something went wrong: {exc}",
        })
        yield f"data: {error_payload}\n\n"

    yield f"data: {json.dumps({'type': 'done'})}\n\n"


# ── Routes ────────────────────────────────────────────────────────────────────

@app.post("/ai/session", response_model=SessionResponse)
async def create_session(authorization: Optional[str] = Header(None)):
    if authorization:
        user_id, _ = _get_user(authorization)
    else:
        import uuid
        user_id = f"anon_{uuid.uuid4().hex[:12]}"
    session = await sm.get_or_create_session(user_id)
    return SessionResponse(session_id=session.id, user_id=user_id)


@app.post("/ai/chat")
async def chat(
    req: ChatRequest,
    authorization: Optional[str] = Header(None),
):
    if authorization:
        user_id, token = _get_user(authorization)
    elif req.user_id:
        user_id = req.user_id
        token = ""
    else:
        raise HTTPException(status_code=400, detail="Either authorization header or user_id is required")
    session_id = req.session_id or user_id

    return StreamingResponse(
        _stream_agent_response(user_id, token, session_id, req.message, req.source),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/ai/history/{session_id}")
async def get_history(session_id: str, authorization: str = Header(None)):
    user_id, _ = _get_user(authorization)
    session = await sm.get_or_create_session(user_id, session_id)
    # Return the session state (message history stored by ADK)
    history = []
    if hasattr(session, "events"):
        for event in session.events:
            if event.content and event.content.parts:
                history.append({
                    "role": event.content.role,
                    "content": "".join(
                        p.text for p in event.content.parts
                        if hasattr(p, "text") and p.text
                    ),
                })
    return {"session_id": session_id, "history": history}


@app.delete("/ai/session/{session_id}")
async def delete_session(session_id: str, authorization: str = Header(None)):
    user_id, _ = _get_user(authorization)
    deleted = await sm.delete_session(user_id, session_id)
    return {"deleted": deleted, "session_id": session_id}


@app.get("/ai/replenishment")
async def replenishment(authorization: str = Header(None)):
    """
    Direct endpoint (no agent) — returns top-5 replenishment items for the sidebar panel.
    Same data as the agent tool, but served as plain JSON for the frontend.
    """
    import json
    user_id, _ = _get_user(authorization)
    from tools.bigquery_tools import get_replenishment_recommendations
    raw = get_replenishment_recommendations(user_id)
    return json.loads(raw)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "syncartiq-ai-assistant"}
