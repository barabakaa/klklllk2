from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Post:
    id: str
    account: str
    text: str
    created_at: str | None = None
    url: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Topic:
    name: str
    keywords: tuple[str, ...]


@dataclass(frozen=True)
class SentimentResult:
    score: float
    label: str
    positive_hits: tuple[str, ...]
    negative_hits: tuple[str, ...]
    token_count: int


@dataclass(frozen=True)
class PostAnalysis:
    post: Post
    topic: str
    matched_terms: tuple[str, ...]
    sentiment: SentimentResult

