# klklllk2

`klklllk2` is a small, privacy-first command line toolkit for tracking topic
sentiment across X/Twitter-style post exports. It is designed for maintainers,
researchers, community managers, and small open-source teams who need a
transparent way to answer:

- Which accounts are driving positive, negative, or neutral discussion around a topic?
- Which topics are changing fastest across a set of posts?
- Which source posts should a human review before publishing a public summary?

The project intentionally starts with CSV/JSONL exports and an optional official
API adapter. It does not ship a scraper and does not encourage bypassing platform
rules.

## Current Status

Early open-source foundation. The repository includes a working CLI, sentiment
scoring, topic matching, report generation, examples, tests, and maintenance
docs. It does not claim public adoption, downloads, or production deployment yet.

## Features

- CSV, JSON, and JSONL ingestion for X/Twitter-like post records.
- TOML topic watchlists with multiple keywords per topic.
- Lexicon-based sentiment scoring with negation, intensifiers, punctuation, and
  emoji handling.
- Account-level and topic-level summaries with dominant-topic detection.
- Optional account database import for CSV, JSON, and JSONL account lists.
- Relevance filtering that keeps only accounts whose main posting topic matches
  a selected focus topic.
- Account characterization based on analyzed posts: tone, posting style,
  expected-topic match, and review flags.
- Daily trend summaries for each topic.
- Markdown, JSON, and CSV reports for review workflows, including a dedicated
  account profile export.
- Input validation with strict mode for CI or release checks.
- Optional official X API adapter skeleton for token-based collection.
- No external runtime dependencies for the core CLI.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
klklllk2 analyze --input examples/sample_posts.csv --topics examples/topics.toml --out reports/demo
```

Without installation, run from the repository root:

```powershell
$env:PYTHONPATH = "src"
python -m klklllk2 analyze --input examples/sample_posts.csv --topics examples/topics.toml --out reports/demo
```

Analyze only accounts that mainly post about a focus topic:

```powershell
python -m klklllk2 analyze --input examples/sample_posts.csv --topics examples/topics.toml --account-db examples/accounts.csv --focus-topic open_source_ai --relevant-only --min-topic-share 0.6 --out reports/relevant
```

The command writes:

- `reports/demo/report.json`
- `reports/demo/report.md`
- `reports/demo/review_queue.csv`
- `reports/demo/account_profiles.csv`

## Commands

Validate a dataset and topic file:

```powershell
klklllk2 validate --input examples/sample_posts.csv --topics examples/topics.toml --account-db examples/accounts.csv
```

Fail analysis if data-quality warnings are found:

```powershell
klklllk2 analyze --input examples/sample_posts.csv --topics examples/topics.toml --out reports/demo --strict
```

Explain a single text snippet:

```powershell
klklllk2 explain "Great docs and reliable tests make open source projects easier to trust."
```

## Input Format

Minimum CSV columns:

```csv
id,account,created_at,text,url
1,@example,2026-05-30T10:00:00Z,"Open source maintainers need better review tools.",https://example.invalid/1
```

Recognized aliases include `author`, `username`, `handle`, `content`,
`full_text`, `tweet`, `date`, `timestamp`, and `link`.

## Topic Watchlist

```toml
[topic.open_source_ai]
keywords = ["open source", "OSS", "Codex", "AI code review"]

[topic.platform_risk]
keywords = ["API limits", "scraping", "rate limit", "terms"]
```

## Account Database

The optional account database helps reviewers keep context about known accounts
without hard-coding that context into post exports.

```csv
account,display_name,group,expected_topics,priority,notes
@maintainerlab,Maintainer Lab,oss-maintainers,open_source_ai;release_quality,high,Core maintainer-focused account.
```

Supported formats are CSV, JSON, and JSONL. Recognized fields include
`account`, `handle`, `username`, `display_name`, `name`, `group`,
`expected_topics`, `topics`, `priority`, and `notes`.

## Example Output

```text
# Sentiment Report

Generated: 2026-06-01T10:00:00Z
Source posts: 8
Matched posts: 7

## open_source_ai

- Posts: 4
- Average sentiment: 0.34
- Labels: positive 3, neutral 1, negative 0
- Top accounts: @maintainerlab, @ossnotes

## Account Characteristics

### @maintainerlab

- Characterization: @maintainerlab mostly posts about open_source_ai with a positive tone.
- Style: specialist; tone: supportive
- Risk flags: none
```

## Design Principles

- Be honest about uncertainty: the report includes source counts and matched
  terms so reviewers can inspect the evidence.
- Keep human review in the loop: sentiment output is a triage signal, not a
  final judgment.
- Respect platform rules: use exported data or official APIs.
- Minimize data retention: avoid storing access tokens or unnecessary personal
  data in reports.

## Roadmap

- Add language-specific lexicons.
- Add duplicate and quote/repost detection.
- Add confidence intervals for small samples.
- Add packaging workflow.
- Add richer official API import commands.
- Add browser-based local dashboard for trend review.
- Add optional local embeddings for account clustering without uploading raw posts.

## OpenAI Codex for OSS Use Case

Codex/API credits would help with realistic maintainer workflows:

- expand tests for edge cases and multilingual posts;
- review PRs and generate focused code-review checklists;
- improve docs and examples;
- triage issue reports into reproducible test cases;
- build CI diagnostics that explain failed report runs.

All AI-generated changes should be reviewed by a human maintainer before merge.

## License

MIT. See [LICENSE](LICENSE).
