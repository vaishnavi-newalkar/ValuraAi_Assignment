import json


def _event(event_type: str, data: dict) -> str:
    return f"event: {event_type}\ndata: {json.dumps(data)}\n\n"


def metadata(agent: str, intent: str) -> str:
    return _event("metadata", {"agent": agent, "intent": intent})


def chunk(content: str) -> str:
    return _event("chunk", {"content": content})


def done() -> str:
    return _event("done", {"status": "complete"})


def error(message: str) -> str:
    return _event("error", {"message": message})
