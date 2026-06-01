from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def write_reports(report: dict[str, Any], output_dir: str | Path) -> tuple[Path, Path, Path, Path]:
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    json_path = target / "report.json"
    markdown_path = target / "report.md"
    csv_path = target / "review_queue.csv"
    accounts_csv_path = target / "account_profiles.csv"

    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    markdown_path.write_text(to_markdown(report), encoding="utf-8")
    _write_review_csv(report, csv_path)
    _write_account_profiles_csv(report, accounts_csv_path)
    return json_path, markdown_path, csv_path, accounts_csv_path


def to_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Sentiment Report",
        "",
        f"Generated: {report['generated_at']}",
        f"Source posts: {report['source_posts']}",
        f"Matched posts: {report['matched_posts']}",
        f"Unmatched posts: {report['unmatched_posts']}",
        "",
    ]

    active_filter = report.get("filter") or {}
    if active_filter:
        selected = active_filter.get("selected_accounts") or []
        lines.extend(
            [
                "## Active Filter",
                "",
                f"- Focus topic: {active_filter.get('focus_topic', 'none')}",
                f"- Relevant only: {active_filter.get('relevant_only', False)}",
                f"- Minimum topic share: {active_filter.get('min_topic_share', 'n/a')}",
                f"- Selected accounts: {', '.join(selected) if selected else 'none'}",
                "",
            ]
        )

    account_database = report.get("account_database") or {}
    if account_database.get("loaded_accounts"):
        missing_profile = account_database.get("listed_without_profile") or []
        lines.extend(
            [
                "## Account Database",
                "",
                f"- Loaded accounts: {account_database.get('loaded_accounts', 0)}",
                f"- Profiled loaded accounts: {account_database.get('profiled_loaded_accounts', 0)}",
                f"- Unlisted profiled accounts: {account_database.get('unlisted_profiled_accounts', 0)}",
                f"- Listed without matched profile: {', '.join(missing_profile) if missing_profile else 'none'}",
                "",
            ]
        )

    lines.extend(["## Topic Summary", ""])
    for topic in report["topics"]:
        labels = topic["labels"]
        lines.extend(
            [
                f"### {topic['name']}",
                "",
                f"- Posts: {topic['posts']}",
                f"- Average sentiment: {topic['average_score']}",
                f"- Labels: positive {labels['positive']}, neutral {labels['neutral']}, negative {labels['negative']}",
                f"- Top accounts: {_format_pairs(topic['top_accounts'])}",
                f"- Matched terms: {_format_pairs(topic['top_terms'])}",
                "",
            ]
        )

    lines.extend(["## Account Characteristics", ""])
    for account in report.get("account_profiles", report.get("accounts", []))[:10]:
        labels = account["labels"]
        risk_flags = account.get("risk_flags") or []
        lines.extend(
            [
                f"### {account['account']}",
                "",
                f"- Characterization: {account.get('characterization') or 'n/a'}",
                f"- Dominant topic: {account.get('dominant_topic', 'none')} "
                f"({account.get('dominant_topic_share', 0.0):.0%})",
                f"- Style: {account.get('posting_style', 'n/a')}; tone: {account.get('tone', 'n/a')}",
                f"- Expected topic match: {account.get('expected_topic_match', 'n/a')}",
                f"- Posts: {account.get('posts', 0)}; topic hits: {account['topic_hits']}; "
                f"average sentiment: {account['average_score']}",
                f"- Labels: positive {labels['positive']}, neutral {labels['neutral']}, negative {labels['negative']}",
                f"- Risk flags: {', '.join(risk_flags) if risk_flags else 'none'}",
                "",
            ]
        )

    lines.extend(["## Daily Trend", ""])
    for row in report.get("daily_trend", [])[:20]:
        lines.append(
            f"- {row['day']} / {row['topic']}: {row['posts']} posts, average {row['average_score']} "
            f"(+{row['positive']} / ={row['neutral']} / -{row['negative']})"
        )
    lines.append("")

    lines.extend(["## Review Queue", ""])
    for item in sorted(report["posts"], key=lambda row: (row["topic"], row["account"], row["id"])):
        sentiment = item["sentiment"]
        lines.extend(
            [
                f"### {item['topic']} / {item['account']} / {sentiment['label']} ({sentiment['score']})",
                "",
                f"Matched: {', '.join(item['matched_terms']) if item['matched_terms'] else 'none'}",
                "",
                f"> {item['text']}",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def _write_review_csv(report: dict[str, Any], path: Path) -> None:
    fieldnames = [
        "topic",
        "account",
        "created_at",
        "label",
        "score",
        "matched_terms",
        "positive_hits",
        "negative_hits",
        "url",
        "text",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for item in sorted(report["posts"], key=lambda row: (row["topic"], row["account"], row["id"])):
            sentiment = item["sentiment"]
            writer.writerow(
                {
                    "topic": item["topic"],
                    "account": item["account"],
                    "created_at": item["created_at"] or "",
                    "label": sentiment["label"],
                    "score": sentiment["score"],
                    "matched_terms": "; ".join(item["matched_terms"]),
                    "positive_hits": "; ".join(sentiment["positive_hits"]),
                    "negative_hits": "; ".join(sentiment["negative_hits"]),
                    "url": item["url"] or "",
                    "text": item["text"],
                }
            )


def _write_account_profiles_csv(report: dict[str, Any], path: Path) -> None:
    fieldnames = [
        "account",
        "display_name",
        "group",
        "priority",
        "expected_topics",
        "expected_topic_match",
        "dominant_topic",
        "dominant_topic_share",
        "relevant_to_focus",
        "tone",
        "posting_style",
        "posts",
        "topic_hits",
        "average_score",
        "positive",
        "neutral",
        "negative",
        "top_topics",
        "risk_flags",
        "characterization",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for account in report.get("account_profiles", report.get("accounts", [])):
            labels = account.get("labels", {})
            writer.writerow(
                {
                    "account": account.get("account", ""),
                    "display_name": account.get("display_name", ""),
                    "group": account.get("group", ""),
                    "priority": account.get("priority", ""),
                    "expected_topics": "; ".join(account.get("expected_topics") or []),
                    "expected_topic_match": account.get("expected_topic_match", ""),
                    "dominant_topic": account.get("dominant_topic", ""),
                    "dominant_topic_share": account.get("dominant_topic_share", ""),
                    "relevant_to_focus": account.get("relevant_to_focus", ""),
                    "tone": account.get("tone", ""),
                    "posting_style": account.get("posting_style", ""),
                    "posts": account.get("posts", 0),
                    "topic_hits": account.get("topic_hits", 0),
                    "average_score": account.get("average_score", 0.0),
                    "positive": labels.get("positive", 0),
                    "neutral": labels.get("neutral", 0),
                    "negative": labels.get("negative", 0),
                    "top_topics": "; ".join(f"{name}:{count}" for name, count in account.get("top_topics", [])),
                    "risk_flags": "; ".join(account.get("risk_flags") or []),
                    "characterization": account.get("characterization", ""),
                }
            )


def _format_pairs(pairs: list[list[Any]] | list[tuple[Any, Any]]) -> str:
    if not pairs:
        return "none"
    return ", ".join(f"{name} ({count})" for name, count in pairs)
