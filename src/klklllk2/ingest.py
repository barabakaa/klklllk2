from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable

from .models import Post


FIELD_ALIASES = {
    "id": ("id", "post_id", "tweet_id", "status_id"),
    "account": ("account", "author", "username", "user", "handle", "screen_name"),
    "text": ("text", "content", "full_text", "tweet", "body", "message"),
    "created_at": ("created_at", "date", "datetime", "timestamp", "time"),
    "url": ("url", "link", "permalink"),
}


def read_posts(path: str | Path) -> list[Post]:
    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(source)

    suffix = source.suffix.lower()
    if suffix == ".csv":
        rows = _read_csv(source)
    elif suffix == ".jsonl":
        rows = _read_jsonl(source)
    elif suffix == ".json":
        rows = _read_json(source)
    else:
        raise ValueError(f"Unsupported input format: {source.suffix}")

    posts = [_row_to_post(row, index) for index, row in enumerate(rows, start=1)]
    return [post for post in posts if post.text.strip()]


def _read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"JSONL line {line_number} is not an object")
            rows.append(value)
    return rows


def _read_json(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if isinstance(value, dict) and isinstance(value.get("posts"), list):
        value = value["posts"]
    if not isinstance(value, list):
        raise ValueError("JSON input must be a list or an object with a 'posts' list")
    if not all(isinstance(row, dict) for row in value):
        raise ValueError("JSON posts must be objects")
    return value


def _row_to_post(row: dict[str, Any], fallback_id: int) -> Post:
    normalized = {str(key).strip().lower(): value for key, value in row.items()}
    post_id = _first_value(normalized, FIELD_ALIASES["id"]) or str(fallback_id)
    account = _first_value(normalized, FIELD_ALIASES["account"]) or "unknown"
    text = _first_value(normalized, FIELD_ALIASES["text"]) or ""
    created_at = _first_value(normalized, FIELD_ALIASES["created_at"])
    url = _first_value(normalized, FIELD_ALIASES["url"])

    return Post(
        id=str(post_id).strip(),
        account=_normalize_account(str(account)),
        text=str(text).strip(),
        created_at=str(created_at).strip() if created_at else None,
        url=str(url).strip() if url else None,
        metadata={key: value for key, value in row.items() if key not in FIELD_ALIASES},
    )


def _first_value(row: dict[str, Any], aliases: Iterable[str]) -> Any | None:
    for alias in aliases:
        value = row.get(alias)
        if value is not None and str(value).strip() != "":
            return value
    return None


def _normalize_account(account: str) -> str:
    value = account.strip()
    if not value or value == "unknown":
        return "unknown"
    return value if value.startswith("@") else f"@{value}"

