from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from typing import Any

from ..models import Post


RECENT_SEARCH_URL = "https://api.x.com/2/tweets/search/recent"


def fetch_recent_search(
    query: str,
    *,
    bearer_token: str | None = None,
    max_results: int = 25,
) -> list[Post]:
    """Fetch recent posts through the official X API.

    This adapter is intentionally small and token-based. It does not scrape web
    pages, does not store credentials, and leaves rate-limit handling to callers.
    """

    token = bearer_token or os.environ.get("X_BEARER_TOKEN")
    if not token:
        raise RuntimeError("Set X_BEARER_TOKEN or pass bearer_token")

    params = {
        "query": query,
        "max_results": str(max(10, min(max_results, 100))),
        "tweet.fields": "created_at,author_id",
    }
    url = f"{RECENT_SEARCH_URL}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return _posts_from_payload(payload)


def _posts_from_payload(payload: dict[str, Any]) -> list[Post]:
    posts = []
    for index, item in enumerate(payload.get("data", []), start=1):
        posts.append(
            Post(
                id=str(item.get("id", index)),
                account=str(item.get("author_id", "unknown")),
                text=str(item.get("text", "")),
                created_at=item.get("created_at"),
            )
        )
    return posts
