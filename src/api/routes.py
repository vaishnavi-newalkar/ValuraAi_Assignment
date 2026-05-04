import asyncio
import logging
import time
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import AsyncIterator
from safety.guard import SafetyGuard
from classifier.classifier import IntentClassifier
from router.router import get_agent
from streaming import sse

log = logging.getLogger("valura.api")
router = APIRouter()

guard = SafetyGuard()
classifier = IntentClassifier()


class QueryRequest(BaseModel):
    message: str
    session_id: str = ""
    history: list[dict] | None = None


async def _pipeline(req: QueryRequest) -> AsyncIterator[str]:
    safety = await asyncio.to_thread(guard.evaluate, req.message)
    if not safety.allowed:
        yield sse.metadata("safety", "violation")
        yield sse.error(safety.response)
        return

    t0 = time.perf_counter()
    intent = await classifier.classify(req.message, req.history)
    agent = get_agent(intent.agent)
    log.info("classify=%s agent=%s latency=%.0fms", intent.intent, agent.name, (time.perf_counter() - t0) * 1000)

    yield sse.metadata(agent.name, intent.intent)

    try:
        async for chunk in agent.run(req.message, intent.entities):
            yield sse.chunk(chunk)
        yield sse.done()
    except Exception as e:
        log.error("agent error: %s", e)
        yield sse.error(str(e))


@router.post("/query")
async def query(req: QueryRequest):
    return StreamingResponse(
        _pipeline(req),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/health")
async def health():
    return {"status": "healthy"}
