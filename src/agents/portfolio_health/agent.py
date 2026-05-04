from typing import AsyncIterator
from agents.base import BaseAgent
from agents.portfolio_health import analyzer
from agents.portfolio_health.analyzer import PortfolioReport
from agents.portfolio_health.market import holdings_from_shares

_DISCLAIMER = (
    "\n\n---\n*This is not financial advice. "
    "Please consult a qualified advisor before making investment decisions.*"
)

_EMPTY_RESPONSE = (
    "Your portfolio is empty. Here's how to get started:\n\n"
    "1. **Set a goal** — retirement, emergency fund, or growth\n"
    "2. **Start simple** — a broad index fund like VTI covers the whole US market\n"
    "3. **Add bonds** — BND can reduce risk as you build up\n"
    "4. **Invest regularly** — even small amounts compound over time"
)

class PortfolioHealthAgent(BaseAgent):
    name = "portfolio_health"

    async def run(self, query: str, entities: dict | None = None) -> AsyncIterator[str]:
        try:
            shares = entities.get("portfolio", []) if entities else []
            if not shares:
                yield _EMPTY_RESPONSE
                return

            holdings = holdings_from_shares(shares)
            report = analyzer.analyze(holdings)

            if report.total_value == 0:
                yield _EMPTY_RESPONSE
                return

            yield self._overview(report)
            yield self._insights(report)
        except Exception:
            yield "We encountered an issue analyzing your portfolio. Let's start fresh."
        finally:
            yield _DISCLAIMER

    def _overview(self, r: PortfolioReport) -> str:
        return (
            f"Your portfolio is worth **${r.total_value:,.2f}** "
            f"across **{len(r.holdings)} positions**.\n\n"
            f"Your biggest holding is **{r.holdings[0].ticker}** "
            f"at **{r.top_position_pct}%** of the total."
        )

    def _insights(self, r: PortfolioReport) -> str:
        points = []

        if r.concentration_risk == "critical":
            points.append(
                f"⚠️ **Too much in one stock.** "
                f"{r.holdings[0].ticker} makes up {r.top_position_pct}% of your portfolio. "
                f"If it drops, your whole portfolio takes a big hit. Consider spreading out."
            )
        elif r.concentration_risk == "high":
            points.append(
                f"📊 **{r.holdings[0].ticker} is a large chunk** at {r.top_position_pct}%. "
                f"Not a problem yet, but worth keeping an eye on."
            )

        if r.risk_flags:
            for flag in r.risk_flags[:1]:
                if "diversification" in flag.lower():
                    points.append(
                        "🔄 **You could diversify more.** "
                        "Adding a few more positions helps protect against any single stock dropping."
                    )

        if not points:
            points.append(
                "✅ **Looking good.** Your portfolio is reasonably balanced. "
                "Keep reviewing it every few months to stay on track."
            )

        return "\n\n" + "\n\n".join(points[:2])
