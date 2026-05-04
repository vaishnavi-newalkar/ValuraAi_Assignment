from abc import ABC, abstractmethod
from typing import AsyncIterator


class BaseAgent(ABC):
    name: str = "base"

    @abstractmethod
    async def run(self, query: str, entities: dict | None = None) -> AsyncIterator[str]:
        yield ""
