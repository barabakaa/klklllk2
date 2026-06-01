from __future__ import annotations

from collections import Counter
from datetime import datetime
from typing import Any

from .models import Post, Topic


def validate_project_inputs(posts: list[Post], topics: list[Topic]) -> dict[str, Any]:
    warnings: list[str] = []

    if not posts:
        warnings.append("No posts were loaded from the input files.")
    if not topics:
        warnings.append("No topics were loaded from the topic file.")

    post_ids = Counter(post.id for post in posts)
    duplicate_ids = sorted(post_id for post_id, count in post_ids.items() if count > 1)
    if duplicate_ids:
        warnings.append(f"Duplicate post ids detected: {', '.join(duplicate_ids[:10])}")

    unknown_accounts = sum(1 for post in posts if post.account == "unknown")
    missing_dates = sum(1 for post in posts if not post.created_at)
    invalid_dates = [post.id for post in posts if post.created_at and not _looks_like_datetime(post.created_at)]
    empty_topic_names = [topic.name for topic in topics if not topic.name.strip()]
    short_keywords = sorted(
        {keyword for topic in topics for keyword in topic.keywords if len(keyword.strip()) < 2}
    )
    duplicate_keywords = _duplicate_keywords(topics)

    if unknown_accounts:
        warnings.append(f"{unknown_accounts} posts have no account/author value.")
    if missing_dates:
        warnings.append(f"{missing_dates} posts have no created_at/date value.")
    if invalid_dates:
        warnings.append(f"{len(invalid_dates)} posts have non-ISO-looking dates: {', '.join(invalid_dates[:10])}")
    if empty_topic_names:
        warnings.append("One or more topic names are empty.")
    if short_keywords:
        warnings.append(f"Very short topic keywords can overmatch: {', '.join(short_keywords[:10])}")
    if duplicate_keywords:
        warnings.append(f"Duplicate keywords across topics: {', '.join(duplicate_keywords[:10])}")

    return {
        "ok": not warnings,
        "post_count": len(posts),
        "topic_count": len(topics),
        "warnings": warnings,
    }


def _looks_like_datetime(value: str) -> bool:
    normalized = value.strip().replace("Z", "+00:00")
    try:
        datetime.fromisoformat(normalized)
    except ValueError:
        return False
    return True


def _duplicate_keywords(topics: list[Topic]) -> list[str]:
    counts = Counter(keyword.casefold() for topic in topics for keyword in topic.keywords)
    return sorted(keyword for keyword, count in counts.items() if count > 1)

