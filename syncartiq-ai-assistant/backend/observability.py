"""observability.py — Langfuse AI observability for the SynCartIQ AI assistant.

Uses Langfuse SDK v4 directly (no GoogleADKInstrumentor) to avoid the
OpenTelemetry async-generator context detach bug in openinference-instrumentation-google-adk.

What gets traced per chat turn:
  - Top-level "agent" observation  (user_id, session_id, input, output, latency)
  - One "generation" span for the LLM call  (model, input → output)
  - One "tool" span per ADK tool call  (name, args → response)

Gracefully disabled when LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY are absent.
"""

from __future__ import annotations

import logging
import os
import time
from contextlib import asynccontextmanager
from typing import Any, Optional

logger = logging.getLogger(__name__)

_enabled = False


# ── One-time startup ──────────────────────────────────────────────────────────

def setup() -> bool:
    """Initialise Langfuse. Call once at FastAPI startup via lifespan."""
    global _enabled

    if not os.getenv("LANGFUSE_PUBLIC_KEY") or not os.getenv("LANGFUSE_SECRET_KEY"):
        logger.info("Langfuse: keys not set — tracing disabled")
        return False

    try:
        from langfuse import get_client
        get_client()   # validates keys + warms the HTTP connection
        _enabled = True
        logger.info(
            "Langfuse observability enabled → %s",
            os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com"),
        )
        return True
    except Exception as exc:
        logger.warning("Langfuse setup failed (tracing disabled): %s", exc)
        return False


# ── Per-turn context ──────────────────────────────────────────────────────────

class _TurnContext:
    """
    Accumulates ADK events for one chat turn and maps them to Langfuse spans.

    Call record_event() for every ADK event, then finish() with the final text.
    Tool spans are opened on function_call parts and closed on function_response parts.
    """

    def __init__(self, agent_obs, generation_obs, start: float):
        self._agent = agent_obs
        self._generation = generation_obs
        self._start = start
        self._open_tools: dict[str, Any] = {}   # tool name → open observation

    def record_event(self, event) -> None:
        if not _enabled or not (event.content and event.content.parts):
            return
        try:
            self._process_parts(event.content.parts)
        except Exception as exc:
            logger.debug("Langfuse record_event: %s", exc)

    def _process_parts(self, parts) -> None:
        from langfuse import get_client
        lf = get_client()

        for part in parts:
            fc = getattr(part, "function_call", None)
            fr = getattr(part, "function_response", None)

            if fc:
                # Open a tool span — will be closed when we see the response
                obs = lf.start_observation(
                    as_type="tool",
                    name=fc.name,
                    input=dict(fc.args) if fc.args else {},
                    metadata={"tool": fc.name},
                )
                self._open_tools[fc.name] = obs

            elif fr:
                obs = self._open_tools.pop(fr.name, None)
                if obs:
                    resp = fr.response
                    # Truncate very large responses so Langfuse UI stays readable
                    output = (
                        resp if not isinstance(resp, str) or len(resp) < 2000
                        else resp[:2000] + "…"
                    )
                    obs.update(output=output)
                    obs.end()

    def finish(self, final_text: str) -> None:
        latency_ms = int((time.time() - self._start) * 1000)

        # Close any tool spans that never received a response
        for obs in self._open_tools.values():
            obs.end()
        self._open_tools.clear()

        if self._generation:
            self._generation.update(
                output=final_text,
                metadata={"latency_ms": latency_ms},
            )
            self._generation.end()
        if self._agent:
            self._agent.update(output=final_text)

        try:
            from langfuse import get_client
            get_client().flush()
        except Exception as exc:
            logger.debug("Langfuse flush: %s", exc)


class _NoopContext:
    def record_event(self, event) -> None:
        pass

    def finish(self, text: str) -> None:
        pass


# ── Public API ────────────────────────────────────────────────────────────────

@asynccontextmanager
async def trace_turn(
    user_id: str,
    session_id: str,
    message: str,
    model: str,
    source: Optional[str] = None,
):
    """
    Async context manager wrapping one user↔agent exchange.

    Yields a _TurnContext; call turn.record_event(event) inside the ADK loop
    and turn.finish(final_text) before exiting.

    Example:
        async with trace_turn(user_id, session_id, msg, model) as turn:
            async for event in runner.run_async(...):
                turn.record_event(event)
                ...
            turn.finish(final_response)
    """
    if not _enabled:
        yield _NoopContext()
        return

    start = time.time()
    agent_obs = generation_obs = None

    try:
        from langfuse import get_client
        lf = get_client()

        # Top-level observation — one per chat turn
        agent_obs = lf.start_observation(
            as_type="agent",
            name="chat_turn",
            input=message,
            user_id=user_id,
            session_id=session_id,
            tags=["adk", model] + ([source] if source else []),
            metadata={"model": model, "source": source or "unknown"},
        )

        # Generation span — represents the LLM call
        generation_obs = lf.start_observation(
            as_type="generation",
            name="adk_orchestrator",
            input=message,
            model=model,
        )

    except Exception as exc:
        logger.debug("Langfuse trace_turn setup: %s", exc)

    try:
        yield _TurnContext(agent_obs, generation_obs, start)
    except Exception:
        # Ensure observations are closed even when the caller's block raises
        try:
            if generation_obs:
                generation_obs.end()
            if agent_obs:
                agent_obs.end()
            from langfuse import get_client
            get_client().flush()
        except Exception:
            pass
        raise
