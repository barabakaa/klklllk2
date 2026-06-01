# Usage Guide

## 1. Prepare Input Data

Use CSV, JSON, or JSONL records with at least text and account information.
The CLI recognizes common column aliases such as `text`, `full_text`, `tweet`,
`account`, `author`, `handle`, `created_at`, `timestamp`, `url`, and `link`.

## 2. Define Topics

Create a TOML file:

```toml
[topic.open_source_ai]
keywords = ["open source", "OSS", "Codex", "AI code review"]

[topic.platform_risk]
keywords = ["API limits", "scraping", "rate limit", "terms"]
```

## 3. Validate

```powershell
klklllk2 validate --input examples/sample_posts.csv --topics examples/topics.toml --account-db examples/accounts.csv
```

Validation catches common issues: duplicate post ids, missing account/date
fields, suspicious dates, very short keywords, and duplicate keywords.

## 4. Add An Account Database

An account database is optional, but useful when reviewers already have a known
set of accounts, account groups, priority tiers, or expected topics.

```csv
account,display_name,group,expected_topics,priority,notes
@maintainerlab,Maintainer Lab,oss-maintainers,open_source_ai;release_quality,high,Core maintainer-focused account.
```

Supported formats are CSV, JSON, and JSONL. The loader accepts common aliases:
`account`, `handle`, `username`, `screen_name`, `display_name`, `name`,
`group`, `segment`, `expected_topics`, `topics`, `topic`, `priority`, `tier`,
and `notes`.

## 5. Analyze

```powershell
klklllk2 analyze --input examples/sample_posts.csv --topics examples/topics.toml --account-db examples/accounts.csv --out reports/demo --strict
```

Use `--include-unmatched` if reviewers need to inspect posts that did not match
any topic.

To keep only accounts whose dominant topic is relevant to a campaign or review
brief, combine `--focus-topic` and `--relevant-only`:

```powershell
klklllk2 analyze --input examples/sample_posts.csv --topics examples/topics.toml --account-db examples/accounts.csv --focus-topic open_source_ai --relevant-only --min-topic-share 0.6 --out reports/open-source-ai
```

This first profiles every account, selects accounts whose dominant topic share
meets the threshold, then rebuilds the report using only the selected accounts.

## 6. Review

Open `report.md` for a readable summary, `report.json` for automation, and
`review_queue.csv` for spreadsheet-based review. Use `account_profiles.csv` to
sort accounts by dominant topic, tone, posting style, expected-topic match, and
risk flags.
