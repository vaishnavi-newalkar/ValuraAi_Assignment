from dataclasses import dataclass

_PRICES: dict[str, float] = {
    "AAPL": 189.84, "MSFT": 420.72, "GOOGL": 176.43, "AMZN": 185.07,
    "NVDA": 878.36, "META": 493.50, "TSLA": 177.48, "JPM": 198.47,
    "V": 279.80, "JNJ": 147.52, "UNH": 527.30, "XOM": 117.23,
    "BND": 72.50, "VTI": 262.30, "GLD": 214.80, "BTC": 63250.00,
}


@dataclass
class Quote:
    ticker: str
    price: float


def get_quote(ticker: str) -> Quote | None:
    price = _PRICES.get(ticker.upper())
    if price is None:
        return None
    return Quote(ticker=ticker.upper(), price=price)


def holdings_from_shares(shares: list[dict]) -> list[dict]:
    result = []
    for s in shares:
        q = get_quote(s["ticker"])
        if q:
            result.append({"ticker": q.ticker, "value": round(q.price * s["shares"], 2)})
    return result
