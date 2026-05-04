from agents.base import BaseAgent
from agents.stub import StubAgent
from agents.portfolio_health.agent import PortfolioHealthAgent

_registry: dict[str, BaseAgent] = {
    "portfolio_health": PortfolioHealthAgent(),
}

_fallback = StubAgent()


def get_agent(agent_name: str) -> BaseAgent:
    return _registry.get(agent_name, _fallback)
