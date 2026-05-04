import json
from typing import AsyncIterator
from agents.base import BaseAgent


class StubAgent(BaseAgent):
    name = "stub"

    async def run(self, query: str, entities: dict | None = None) -> AsyncIterator[str]:
        yield json.dumps({
            "intent": entities.get("intent", "unknown") if entities else "unknown",
            "agent": self.name,
            "entities": entities or {},
            "message": "not implemented"
        })
