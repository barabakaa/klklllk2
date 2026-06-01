from __future__ import annotations

from collections import Counter, defaultdict
from datetime import UTC, datetime
from statistics import mean
from typing import Any

from .accounts import AccountRecord
from .models import Post, PostAnalysis, Topic
from .sentiment import score_text
from .topics import match_topic


def analyze_posts(
    posts: list[Post],
    topics: list[Topic],
    *,
    account_db: dict[str, AccountRecord] | None = None,
    focus_topic: str | None = None,
    min_topic_share: float = 0.5,
    filter_info: dict[str, Any] | None = None,
    include_unmatched: bool = False,
) -> dict[str, Any]:
    analyses: list[PostAnalysis] = []
    unmatched = 0

    for post in posts:
        matched_any = False
        for topic in topics:
            matched_terms = match_topic(post, topic)
            if not matched_terms:
                continue
            matched_any = True
            analyses.append(
                PostAnalysis(
                    post=post,
                    topic=topic.name,
                    matched_terms=matched_terms,
                    sentiment=score_text(post.text),
                )
            )
        if not matched_any:
            unmatched += 1
            if include_unmatched:
                analyses.append(
                    PostAnalysis(
                        post=post,
                        topic="_unmatched",
                        matched_terms=(),
                        sentiment=score_text(post.text),
                    )
                )

    account_profiles = _summarize_accounts(
        analyses,
        account_db=account_db or {},
        focus_topic=focus_topic,
        min_topic_share=min_topic_share,
    )

    return {
        "generated_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
        "source_posts": len(posts),
        "matched_posts": len({item.post.id for item in analyses if item.topic != "_unmatched"}),
        "unmatched_posts": unmatched,
        "filter": filter_info or {},
        "account_database": _summarize_account_database(account_profiles, account_db or {}),
        "topics": _summarize_topics(analyses),
        "accounts": account_profiles,
        "account_profiles": account_profiles,
        "daily_trend": _summarize_daily_trend(analyses),
        "posts": [_analysis_to_dict(item) for item in analyses],
    }


def _summarize_topics(analyses: list[PostAnalysis]) -> list[dict[str, Any]]:
    grouped: dict[str, list[PostAnalysis]] = defaultdict(list)
    for item in analyses:
        grouped[item.topic].append(item)

    summaries = []
    for topic_name in sorted(grouped):
        items = grouped[topic_name]
        label_counts = Counter(item.sentiment.label for item in items)
        account_counts = Counter(item.post.account for item in items)
        term_counts = Counter(term for item in items for term in item.matched_terms)
        scores = [item.sentiment.score for item in items]
        summaries.append(
            {
                "name": topic_name,
                "posts": len(items),
                "average_score": round(mean(scores), 4) if scores else 0.0,
                "labels": {
                    "positive": label_counts.get("positive", 0),
                    "neutral": label_counts.get("neutral", 0),
                    "negative": label_counts.get("negative", 0),
                },
                "top_accounts": account_counts.most_common(5),
                "top_terms": term_counts.most_common(8),
            }
        )
    return summaries


def select_relevant_accounts(
    report: dict[str, Any],
    focus_topic: str,
    *,
    min_topic_share: float = 0.5,
) -> set[str]:
    return {
        account["account"]
        for account in report.get("account_profiles", [])
        if account.get("dominant_topic") == focus_topic
        and float(account.get("dominant_topic_share") or 0.0) >= min_topic_share
    }


def _summarize_accounts(
    analyses: list[PostAnalysis],
    *,
    account_db: dict[str, AccountRecord],
    focus_topic: str | None,
    min_topic_share: float,
) -> list[dict[str, Any]]:
    grouped: dict[str, list[PostAnalysis]] = defaultdict(list)
    for item in analyses:
        grouped[item.post.account].append(item)

    accounts = []
    for account in sorted(grouped):
        items = grouped[account]
        label_counts = Counter(item.sentiment.label for item in items)
        topic_counts = Counter(item.topic for item in items)
        scores = [item.sentiment.score for item in items]
        dominant_topic, dominant_share = _dominant_topic(topic_counts)
        record = account_db.get(account)
        average_score = round(mean(scores), 4) if scores else 0.0
        relevance = (
            dominant_topic == focus_topic and dominant_share >= min_topic_share
            if focus_topic
            else None
        )
        risk_flags = _account_risk_flags(
            record=record,
            focus_topic=focus_topic,
            dominant_topic=dominant_topic,
            dominant_share=dominant_share,
            min_topic_share=min_topic_share,
            posts=len({item.post.id for item in items}),
            negative=label_counts.get("negative", 0),
            total=len(items),
        )
        expected_topic_match = (
            dominant_topic in record.expected_topics
            if record and record.expected_topics and dominant_topic != "none"
            else None
        )
        accounts.append(
            {
                "account": account,
                "display_name": record.display_name if record else "",
                "group": record.group if record else "",
                "priority": record.priority if record else "",
                "expected_topics": list(record.expected_topics) if record else [],
                "expected_topic_match": expected_topic_match,
                "posts": len({item.post.id for item in items}),
                "topic_hits": len(items),
                "average_score": average_score,
                "dominant_topic": dominant_topic,
                "dominant_topic_share": dominant_share,
                "relevant_to_focus": relevance,
                "tone": _tone_label(average_score, label_counts.get("negative", 0), len(items)),
                "posting_style": _posting_style(dominant_share, len(topic_counts)),
                "characterization": _characterization(account, dominant_topic, dominant_share, average_score),
                "risk_flags": risk_flags,
                "labels": {
                    "positive": label_counts.get("positive", 0),
                    "neutral": label_counts.get("neutral", 0),
                    "negative": label_counts.get("negative", 0),
                },
                "top_topics": topic_counts.most_common(5),
            }
        )
    return sorted(accounts, key=lambda row: (-row["topic_hits"], row["account"]))


def _dominant_topic(topic_counts: Counter[str]) -> tuple[str, float]:
    cleaned = Counter({topic: count for topic, count in topic_counts.items() if topic != "_unmatched"})
    if not cleaned:
        return "none", 0.0
    topic, count = cleaned.most_common(1)[0]
    total = sum(cleaned.values())
    return topic, round(count / total, 4) if total else 0.0


def _tone_label(average_score: float, negative: int, total: int) -> str:
    negative_share = negative / total if total else 0.0
    if average_score >= 0.25 and negative_share < 0.35:
        return "supportive"
    if average_score <= -0.25 or negative_share >= 0.5:
        return "critical"
    if negative_share >= 0.25:
        return "cautious"
    return "balanced"


def _posting_style(dominant_share: float, topic_count: int) -> str:
    if dominant_share >= 0.75:
        return "specialist"
    if topic_count >= 3:
        return "multi-topic"
    if dominant_share >= 0.45:
        return "topic-adjacent"
    return "low-signal"


def _characterization(account: str, dominant_topic: str, dominant_share: float, average_score: float) -> str:
    if dominant_topic == "none":
        return f"{account} has no strong topic signal in the loaded posts."
    tone = "positive" if average_score >= 0.15 else "negative" if average_score <= -0.15 else "mixed"
    return (
        f"{account} mostly posts about {dominant_topic} "
        f"({dominant_share:.0%} of matched topic hits) with a {tone} tone."
    )


def _account_risk_flags(
    *,
    record: AccountRecord | None,
    focus_topic: str | None,
    dominant_topic: str,
    dominant_share: float,
    min_topic_share: float,
    posts: int,
    negative: int,
    total: int,
) -> list[str]:
    flags: list[str] = []
    if record is None:
        flags.append("missing_account_db")
    if posts < 2:
        flags.append("low_sample")
    if focus_topic and (dominant_topic != focus_topic or dominant_share < min_topic_share):
        flags.append("off_topic_for_focus")
    if record and record.expected_topics and dominant_topic not in record.expected_topics:
        flags.append("expected_topic_mismatch")
    if total and negative / total >= 0.5:
        flags.append("mostly_negative")
    return flags


def _summarize_account_database(
    account_profiles: list[dict[str, Any]],
    account_db: dict[str, AccountRecord],
) -> dict[str, Any]:
    profiled_accounts = {account["account"] for account in account_profiles}
    listed_accounts = set(account_db)
    return {
        "loaded_accounts": len(listed_accounts),
        "profiled_loaded_accounts": len(profiled_accounts & listed_accounts),
        "unlisted_profiled_accounts": len(profiled_accounts - listed_accounts),
        "listed_without_profile": sorted(listed_accounts - profiled_accounts),
    }


def _summarize_daily_trend(analyses: list[PostAnalysis]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[PostAnalysis]] = defaultdict(list)
    for item in analyses:
        grouped[(_day_key(item.post.created_at), item.topic)].append(item)

    trend = []
    for (day, topic), items in sorted(grouped.items()):
        label_counts = Counter(item.sentiment.label for item in items)
        scores = [item.sentiment.score for item in items]
        trend.append(
            {
                "day": day,
                "topic": topic,
                "posts": len(items),
                "average_score": round(mean(scores), 4) if scores else 0.0,
                "positive": label_counts.get("positive", 0),
                "neutral": label_counts.get("neutral", 0),
                "negative": label_counts.get("negative", 0),
            }
        )
    return trend


def _day_key(created_at: str | None) -> str:
    if not created_at:
        return "unknown"
    value = created_at.strip()
    if len(value) >= 10:
        return value[:10]
    return "unknown"


def _analysis_to_dict(item: PostAnalysis) -> dict[str, Any]:
    return {
        "id": item.post.id,
        "account": item.post.account,
        "created_at": item.post.created_at,
        "url": item.post.url,
        "topic": item.topic,
        "matched_terms": list(item.matched_terms),
        "sentiment": {
            "score": item.sentiment.score,
            "label": item.sentiment.label,
            "positive_hits": list(item.sentiment.positive_hits),
            "negative_hits": list(item.sentiment.negative_hits),
            "token_count": item.sentiment.token_count,
        },
        "text": item.post.text,
    }
