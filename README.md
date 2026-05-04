# ValuraAI

A production-grade, highly concurrent FastAPI microservice for financial portfolio analysis and conversational AI routing. Built with a focus on streaming (SSE), low latency, and robust architectural boundaries.

## Overview
ValuraAI provides an AI-driven financial assistance pipeline. User queries are routed through a multi-stage pipeline consisting of a deterministic safety guardrail, an LLM-based intent classifier, and a dynamic agent router. Responses are streamed directly to the client via Server-Sent Events (SSE) to ensure immediate perceived responsiveness.

## Architecture
- **API Layer (`src/api`)**: Exposes FastAPI endpoints (`/api/v1/query`) and manages the async streaming lifecycle.
- **Safety Guard (`src/safety`)**: Synchronous, regex-based heuristic engine evaluating query safety against categories like insider trading and market manipulation.
- **Classifier (`src/classifier`)**: Async integration with OpenAI (`gpt-4o-mini`) using zero-shot prompts to extract structured intents and entities.
- **Agent Router (`src/router` & `src/agents`)**: Dispatches the intent to specialized agents (e.g., `PortfolioHealthAgent`, `StubAgent`) which asynchronously yield insight chunks.
- **Streaming Controller (`src/streaming`)**: Normalizes all outputs into standard SSE events (`metadata` → `chunk` → `done` | `error`).

## Decisions
- **`src`-Layout**: The project strictly adheres to the standard `src` layout for explicit namespace management, avoiding anti-pattern root-level `__init__.py` files.
- **Strict SSE Sequencing**: Designed the pipeline to explicitly yield `metadata` prior to execution of generative agents to immediately unblock client hydration.
- **Offloaded CPU Bounds**: The safety guard utilizes dense regex operations; wrapped in `asyncio.to_thread` to prevent event-loop blocking.
- **Pydantic Settings**: Centralized environment validation and parsing for predictable deployment behavior.

## Tradeoffs
- **Regex Safety vs. LLM Safety**: We opted for a pure Regex engine for the safety guard over an LLM. *Tradeoff*: We achieve <5ms latency and zero cost, but sacrifice contextual nuance (e.g., false positives on edge cases).
- **Stateless Execution**: The application is currently completely stateless. *Tradeoff*: Simplifies scaling and deployment, but requires the client to inject `entities` (like the user's portfolio) on every request.
- **Single-Intent Routing**: The pipeline only routes to a single agent per query. Complex multi-intent queries are heavily penalized or pushed to a fallback.

## Setup
1. **Environment Initialization:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Configuration:**
   ```bash
   cp .env.example .env
   ```
   Fill in the `.env` file, critically `VALURA_OPENAI_API_KEY`.

## Running the App
To run the server with the correct module resolution paths:
```bash
# Unix/Linux/macOS
PYTHONPATH=src uvicorn main:app --reload

# Windows (PowerShell)
$env:PYTHONPATH="src"; uvicorn main:app --reload
```

## Running Tests
Tests are centralized in the `tests/` directory.
```bash
PYTHONPATH=src pytest tests/
```

## Performance & Cost
- **Latency**: Safety checks execute in negligible time. TTFB (Time To First Byte) relies solely on the fast LLM classification layer.
- **Concurrency**: Fully non-blocking. Supports massive concurrency bounds within standard ASGI parameters.
- **Cost**: Intent classification strictly restricts `max_tokens=60` against `gpt-4o-mini`, keeping API costs functionally zero at low volume and minimal at scale.

## Future Improvements
1. **Dynamic Market Data**: Replace static `_PRICES` mocks with a live integration (e.g., Polygon.io or Alpaca).
2. **Redis Caching**: Implement an intent caching layer for generic or identical queries to bypass the LLM classification entirely.
3. **ML-Based Safety**: Swap regex heuristics with a lightweight, local ONNX NLP model for nuanced content moderation.
4. **Agent Orchestration**: Allow multi-agent routing for compound user queries via an advanced execution graph.

# ValuraAi_Assignment
