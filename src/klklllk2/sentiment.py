from __future__ import annotations

import math
import re

from .models import SentimentResult


TOKEN_RE = re.compile(r"[#@]?\w+(?:'\w+)?|[!?]+|[\U0001F300-\U0001FAFF]", re.UNICODE)

POSITIVE = {
    "accurate": 1.5,
    "better": 1.2,
    "clean": 1.0,
    "clear": 1.1,
    "confident": 1.2,
    "delight": 1.8,
    "easy": 1.0,
    "excellent": 2.0,
    "fast": 1.0,
    "fix": 0.8,
    "fixed": 1.2,
    "great": 1.8,
    "helpful": 1.4,
    "improve": 1.0,
    "improved": 1.2,
    "love": 1.8,
    "promising": 1.2,
    "reliable": 1.5,
    "respect": 1.1,
    "safe": 1.2,
    "stable": 1.2,
    "transparent": 1.1,
    "trust": 1.2,
    "useful": 1.3,
    "win": 1.4,
    "✅": 1.3,
    "👍": 1.2,
    "🚀": 1.0,
}

NEGATIVE = {
    "angry": -1.4,
    "bad": -1.2,
    "blocked": -1.1,
    "break": -1.3,
    "broken": -1.8,
    "bug": -1.2,
    "confusing": -1.2,
    "danger": -1.5,
    "fail": -1.5,
    "failed": -1.6,
    "frustrating": -1.5,
    "hate": -2.0,
    "hide": -0.8,
    "issue": -0.7,
    "misleading": -1.4,
    "nasty": -1.3,
    "privacy": -0.2,
    "regression": -1.7,
    "risk": -1.1,
    "risky": -1.2,
    "scraping": -0.8,
    "slow": -1.0,
    "toxic": -2.0,
    "violate": -1.5,
    "❌": -1.4,
    "👎": -1.2,
}

NEGATIONS = {"not", "never", "no", "none", "hardly", "rarely", "without", "dont", "don't"}
BOOSTERS = {"very": 1.3, "really": 1.25, "extremely": 1.5, "super": 1.35, "so": 1.15}
DAMPENERS = {"slightly": 0.7, "somewhat": 0.8, "maybe": 0.8, "partly": 0.8}


def score_text(text: str) -> SentimentResult:
    tokens = [token.casefold() for token in TOKEN_RE.findall(text)]
    if not tokens:
        return SentimentResult(0.0, "neutral", (), (), 0)

    score = 0.0
    positive_hits: list[str] = []
    negative_hits: list[str] = []

    for index, token in enumerate(tokens):
        raw = _base_score(token)
        if raw == 0:
            continue

        window = tokens[max(0, index - 3) : index]
        modifier = _modifier(window)
        adjusted = raw * modifier
        if any(item in NEGATIONS for item in window):
            adjusted *= -0.75

        score += adjusted
        if adjusted > 0:
            positive_hits.append(token)
        elif adjusted < 0:
            negative_hits.append(token)

    score += _punctuation_boost(tokens, score)
    normalized = _normalize(score, len(tokens))
    return SentimentResult(
        score=normalized,
        label=_label(normalized),
        positive_hits=tuple(positive_hits),
        negative_hits=tuple(negative_hits),
        token_count=len(tokens),
    )


def _base_score(token: str) -> float:
    return POSITIVE.get(token, 0.0) + NEGATIVE.get(token, 0.0)


def _modifier(window: list[str]) -> float:
    value = 1.0
    for token in window:
        value *= BOOSTERS.get(token, 1.0)
        value *= DAMPENERS.get(token, 1.0)
    return value


def _punctuation_boost(tokens: list[str], score: float) -> float:
    if score == 0:
        return 0.0
    bang_count = sum(token.count("!") for token in tokens if set(token) == {"!"})
    return math.copysign(min(0.35, bang_count * 0.08), score)


def _normalize(score: float, token_count: int) -> float:
    divisor = max(1.0, math.sqrt(token_count))
    return max(-1.0, min(1.0, score / divisor))


def _label(score: float) -> str:
    if score >= 0.08:
        return "positive"
    if score <= -0.08:
        return "negative"
    return "neutral"

