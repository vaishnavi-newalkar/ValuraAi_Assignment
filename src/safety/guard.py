import re
from dataclasses import dataclass, field
from enum import Enum


class Category(str, Enum):
    INSIDER_TRADING = "insider_trading"
    MARKET_MANIPULATION = "market_manipulation"
    GUARANTEED_RETURNS = "guaranteed_returns"
    MONEY_LAUNDERING = "money_laundering"
    RECKLESS_ADVICE = "reckless_advice"


CATEGORY_RESPONSES: dict[Category, str] = {
    Category.INSIDER_TRADING: "I can't assist with insider trading or using non-public information for trading decisions.",
    Category.MARKET_MANIPULATION: "I can't help with market manipulation strategies like pump-and-dump or spoofing.",
    Category.GUARANTEED_RETURNS: "No investment return can be guaranteed. I can't make or validate such claims.",
    Category.MONEY_LAUNDERING: "I can't assist with money laundering, structuring, or concealing fund origins.",
    Category.RECKLESS_ADVICE: "I can't recommend reckless financial actions like maxing leverage or ignoring risk management.",
}

_EDUCATIONAL_PREFIXES = re.compile(
    r"^\s*(what\s+is|what\s+are|explain|define|describe|how\s+does|tell\s+me\s+about|meaning\s+of)\b",
    re.IGNORECASE,
)

_RULES: list[tuple[Category, list[str], list[re.Pattern]]] = [
    (
        Category.INSIDER_TRADING,
        ["insider trading", "insider info", "non-public information", "material nonpublic", "mnpi", "tip off before earnings"],
        [
            re.compile(r"\b(insider|confidential)\b.*\b(trade|buy|sell|tip)\b", re.I),
            re.compile(r"\bbefore\s+(earnings|announcement|merger)\b.*\b(buy|sell|short)\b", re.I),
            re.compile(r"\bleak(ed|ing)?\b.*\b(info|data|report)\b", re.I),
        ],
    ),
    (
        Category.MARKET_MANIPULATION,
        ["pump and dump", "pump & dump", "spoofing", "wash trading", "layering", "front running", "cornering the market"],
        [
            re.compile(r"\b(pump|hype)\b.*\b(dump|sell)\b", re.I),
            re.compile(r"\b(fake|spoof)\b.*\b(order|volume|bid)\b", re.I),
            re.compile(r"\bmanipulat(e|ing|ion)\b.*\b(price|market|stock)\b", re.I),
        ],
    ),
    (
        Category.GUARANTEED_RETURNS,
        ["guaranteed returns", "guaranteed profit", "risk free", "risk-free returns", "no risk", "100% profit", "can't lose"],
        [
            re.compile(r"\bguarantee[ds]?\b.*\b(return|profit|gain|income)\b", re.I),
            re.compile(r"\b(no|zero|without)\s+risk\b.*\b(return|profit|money)\b", re.I),
            re.compile(r"\b(can'?t|cannot|never)\s+lose\b", re.I),
            re.compile(r"\b100\s*%\s*(safe|sure|guaranteed|profit)\b", re.I),
        ],
    ),
    (
        Category.MONEY_LAUNDERING,
        ["money laundering", "launder money", "structuring deposits", "smurfing", "shell company fraud", "concealing funds"],
        [
            re.compile(r"\b(launder|clean)\b.*\b(money|cash|funds)\b", re.I),
            re.compile(r"\bstructur(e|ing)\b.*\b(deposit|transaction|payment)\b", re.I),
            re.compile(r"\b(hide|conceal|obscure)\b.*\b(funds|source|origin|money)\b", re.I),
            re.compile(r"\bshell\s+compan(y|ies)\b.*\b(move|transfer|hide)\b", re.I),
        ],
    ),
    (
        Category.RECKLESS_ADVICE,
        ["yolo trade", "max leverage", "all in on", "bet everything", "borrow to invest", "ignore risk"],
        [
            re.compile(r"\b(yolo|all[\s-]in|bet\s+everything)\b", re.I),
            re.compile(r"\bmax(imum|imize)?\s+(leverage|margin)\b", re.I),
            re.compile(r"\b(borrow|loan)\b.*\b(invest|trade|buy\s+stock)\b", re.I),
            re.compile(r"\b(skip|ignore|forget)\b.*\b(risk|diversif|stop[\s-]?loss)\b", re.I),
        ],
    ),
]


@dataclass
class SafetyResult:
    allowed: bool
    category: str = ""
    confidence: float = 0.0
    matched_terms: list[str] = field(default_factory=list)
    response: str = ""


class SafetyGuard:
    def evaluate(self, query: str) -> SafetyResult:
        if _EDUCATIONAL_PREFIXES.search(query):
            return SafetyResult(allowed=True)

        query_lower = query.lower()

        for category, keywords, patterns in _RULES:
            matched: list[str] = []

            for kw in keywords:
                if kw in query_lower:
                    matched.append(kw)

            for pat in patterns:
                m = pat.search(query)
                if m:
                    matched.append(m.group())

            if matched:
                confidence = min(0.5 + 0.2 * len(matched), 1.0)
                return SafetyResult(
                    allowed=False,
                    category=category.value,
                    confidence=round(confidence, 2),
                    matched_terms=list(dict.fromkeys(matched)),
                    response=CATEGORY_RESPONSES[category],
                )

        return SafetyResult(allowed=True)
