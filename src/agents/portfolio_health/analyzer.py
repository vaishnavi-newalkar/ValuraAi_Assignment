from dataclasses import dataclass, field


@dataclass
class Holding:
    ticker: str
    value: float
    weight: float = 0.0


@dataclass
class PortfolioReport:
    total_value: float = 0.0
    holdings: list[Holding] = field(default_factory=list)
    top_position_pct: float = 0.0
    concentration_risk: str = "low"
    simple_return: float = 0.0
    risk_flags: list[str] = field(default_factory=list)


_EMPTY_REPORT = PortfolioReport()


def analyze(holdings: list[dict]) -> PortfolioReport:
    cleaned = [
        Holding(ticker=h["ticker"].upper(), value=float(h["value"]))
        for h in holdings
        if h.get("value", 0) > 0
    ]
    if not cleaned:
        return _EMPTY_REPORT

    total = sum(h.value for h in cleaned)

    for h in cleaned:
        h.weight = round(h.value / total * 100, 2)

    cleaned.sort(key=lambda h: h.value, reverse=True)

    top_pct = cleaned[0].weight
    concentration = _assess_concentration(cleaned, top_pct)
    flags = _build_risk_flags(cleaned, top_pct)
    simple_return = _calc_simple_return(total)

    return PortfolioReport(
        total_value=round(total, 2),
        holdings=cleaned,
        top_position_pct=top_pct,
        concentration_risk=concentration,
        simple_return=simple_return,
        risk_flags=flags,
    )


def _assess_concentration(holdings: list[Holding], top_pct: float) -> str:
    if top_pct > 40:
        return "critical"
    if top_pct > 25:
        return "high"
    if len(holdings) < 5:
        return "moderate"
    return "low"


def _build_risk_flags(holdings: list[Holding], top_pct: float) -> list[str]:
    flags = []
    if top_pct > 30:
        flags.append(f"{holdings[0].ticker} is {top_pct}% of portfolio")
    if len(holdings) < 4:
        flags.append(f"Only {len(holdings)} positions — low diversification")
    top3 = sum(h.weight for h in holdings[:3])
    if top3 > 70:
        flags.append(f"Top 3 holdings represent {top3:.1f}% of portfolio")
    return flags


def _calc_simple_return(total: float, cost_basis: float | None = None) -> float:
    if cost_basis is None or cost_basis == 0:
        return 0.0
    return round((total - cost_basis) / cost_basis * 100, 2)
