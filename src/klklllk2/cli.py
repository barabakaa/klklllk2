from __future__ import annotations

import argparse
from pathlib import Path

from .accounts import load_account_database
from .analysis import analyze_posts, select_relevant_accounts
from .ingest import read_posts
from .models import Post
from .quality import validate_project_inputs
from .report import write_reports
from .sentiment import score_text
from .topics import load_topics


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="klklllk2",
        description="Privacy-first topic sentiment analysis for X/Twitter-style exports.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="Analyze exported posts")
    analyze.add_argument("--input", action="append", required=True, help="CSV, JSON, or JSONL input path")
    analyze.add_argument("--topics", required=True, help="TOML topic watchlist")
    analyze.add_argument("--account-db", help="Optional CSV, JSON, or JSONL account database")
    analyze.add_argument("--focus-topic", help="Topic name used for account relevance filtering")
    analyze.add_argument("--relevant-only", action="store_true", help="Analyze only accounts whose dominant topic matches --focus-topic")
    analyze.add_argument("--min-topic-share", type=float, default=0.5, help="Minimum dominant-topic share for relevance filtering")
    analyze.add_argument("--out", default="reports/latest", help="Output directory")
    analyze.add_argument("--include-unmatched", action="store_true", help="Include unmatched posts in the review queue")
    analyze.add_argument("--strict", action="store_true", help="Fail when validation warnings are found")
    analyze.set_defaults(func=_analyze)

    validate = subparsers.add_parser("validate", help="Validate input files and topic configuration")
    validate.add_argument("--input", action="append", required=True, help="CSV, JSON, or JSONL input path")
    validate.add_argument("--topics", required=True, help="TOML topic watchlist")
    validate.add_argument("--account-db", help="Optional CSV, JSON, or JSONL account database")
    validate.set_defaults(func=_validate)

    explain = subparsers.add_parser("explain", help="Score a single text snippet")
    explain.add_argument("text", help="Text to score")
    explain.set_defaults(func=_explain)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


def _analyze(args: argparse.Namespace) -> int:
    posts = _read_many(args.input)
    topics = load_topics(args.topics)
    account_db = load_account_database(args.account_db)
    validation = validate_project_inputs(posts, topics)
    if validation["warnings"]:
        for warning in validation["warnings"]:
            print(f"warning: {warning}")
        if args.strict:
            return 2

    report = analyze_posts(
        posts,
        topics,
        account_db=account_db,
        focus_topic=args.focus_topic,
        min_topic_share=args.min_topic_share,
        include_unmatched=args.include_unmatched,
    )
    if args.relevant_only:
        if not args.focus_topic:
            print("error: --relevant-only requires --focus-topic")
            return 2
        relevant_accounts = select_relevant_accounts(
            report,
            args.focus_topic,
            min_topic_share=args.min_topic_share,
        )
        posts = [post for post in posts if post.account in relevant_accounts]
        report = analyze_posts(
            posts,
            topics,
            account_db=account_db,
            focus_topic=args.focus_topic,
            min_topic_share=args.min_topic_share,
            filter_info={
                "focus_topic": args.focus_topic,
                "relevant_only": True,
                "min_topic_share": args.min_topic_share,
                "selected_accounts": sorted(relevant_accounts),
            },
            include_unmatched=args.include_unmatched,
        )

    json_path, markdown_path, review_csv_path, accounts_csv_path = write_reports(report, Path(args.out))
    print(f"Wrote {json_path}")
    print(f"Wrote {markdown_path}")
    print(f"Wrote {review_csv_path}")
    print(f"Wrote {accounts_csv_path}")
    return 0


def _validate(args: argparse.Namespace) -> int:
    posts = _read_many(args.input)
    topics = load_topics(args.topics)
    account_db = load_account_database(args.account_db)
    result = validate_project_inputs(posts, topics)
    print(f"posts={result['post_count']}")
    print(f"topics={result['topic_count']}")
    if args.account_db:
        print(f"accounts={len(account_db)}")
    if result["warnings"]:
        for warning in result["warnings"]:
            print(f"warning: {warning}")
        return 1
    print("ok")
    return 0


def _explain(args: argparse.Namespace) -> int:
    result = score_text(args.text)
    print(f"label={result.label}")
    print(f"score={result.score}")
    print(f"positive_hits={', '.join(result.positive_hits) or 'none'}")
    print(f"negative_hits={', '.join(result.negative_hits) or 'none'}")
    return 0


def _read_many(paths: list[str]) -> list[Post]:
    posts = []
    for input_path in paths:
        posts.extend(read_posts(input_path))
    return posts
