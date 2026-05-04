import asyncio
import logging
from pydantic import BaseModel, Field
from openai import AsyncOpenAI
from core.config import get_settings

log = logging.getLogger("valura.classifier")


class ClassifiedIntent(BaseModel):
    intent: str = Field(description="Detected intent name")
    agent: str = Field(description="Agent to handle this intent")
    confidence: float = Field(ge=0.0, le=1.0)
    entities: dict = Field(default_factory=dict)


FALLBACK = ClassifiedIntent(intent="unknown", agent="support", confidence=0.0, entities={})

_SYSTEM_PROMPT = (
    "Classify financial query intent. JSON only.\n"
    "portfolio_health->portfolio_health|unknown->support\n"
    '{"intent":"<>","agent":"<>","confidence":<0-1>,"entities":{}}'
)


class IntentClassifier:
    def __init__(self):
        s = get_settings()
        self._client = AsyncOpenAI(api_key=s.valura_openai_api_key)
        self._model = s.openai_model
        self._max_tokens = 60
        self._timeout = s.classifier_timeout_s

    async def classify(self, query: str, history: list[dict] | None = None) -> ClassifiedIntent:
        messages = [{"role": "system", "content": _SYSTEM_PROMPT}]
        if history:
            for msg in history[-2:]:
                messages.append({"role": msg["role"], "content": msg["content"][:200]})
        messages.append({"role": "user", "content": query[:500]})

        try:
            resp = await asyncio.wait_for(
                self._client.chat.completions.create(
                    model=self._model,
                    messages=messages,
                    max_tokens=self._max_tokens,
                    temperature=0.0,
                ),
                timeout=self._timeout,
            )
            raw = resp.choices[0].message.content.strip()
            return ClassifiedIntent.model_validate_json(raw)
        except asyncio.TimeoutError:
            log.warning("classify timeout after %.1fs", self._timeout)
            return FALLBACK
        except Exception as e:
            log.error("classify error: %s", e)
            return FALLBACK
