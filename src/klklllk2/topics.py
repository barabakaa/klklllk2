from __future__ import annotations

import re
import tomllib
from pathlib import Path

from .models import Post, Topic


def load_topics(path: str | Path) -> list[Topic]:
    source = Path(path)
    with source.open("rb") as handle:
        data = tomllib.load(handle)

    raw_topics = data.get("topic")
    if not isinstance(raw_topics, dict):
        raise ValueError("Topic file must contain [topic.<name>] sections")

    topics: list[Topic] = []
    for name, config in raw_topics.items():
        if not isinstance(config, dict):
            raise ValueError(f"Topic {name!r} must be a table")
        keywords = config.get("keywords")
        if not isinstance(keywords, list) or not all(isinstance(item, str) for item in keywords):
            raise ValueError(f"Topic {name!r} must define keywords as a list of strings")
        cleaned = tuple(keyword.strip() for keyword in keywords if keyword.strip())
        if not cleaned:
            raise ValueError(f"Topic {name!r} has no usable keywords")
        topics.append(Topic(name=name, keywords=cleaned))

    return topics


def match_topic(post: Post, topic: Topic) -> tuple[str, ...]:
    text = post.text.casefold()
    matches: list[str] = []
    for keyword in topic.keywords:
        if _contains_keyword(text, keyword.casefold()):
            matches.append(keyword)
    return tuple(matches)


def _contains_keyword(text: str, keyword: str) -> bool:
    if keyword.startswith("#") or " " in keyword:
        return keyword in text
    pattern = re.compile(rf"(?<![\w@#]){re.escape(keyword)}(?![\w-])", re.IGNORECASE)
    return bool(pattern.search(text))

