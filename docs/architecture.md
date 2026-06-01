# Architecture

`klklllk2` is intentionally simple:

1. `ingest` normalizes exported posts into a stable internal model.
2. `accounts` optionally loads known account records from CSV, JSON, or JSONL.
3. `topics` loads topic watchlists from TOML.
4. `sentiment` scores each matched post with a transparent lexical model.
5. `quality` checks common data and topic configuration problems.
6. `analysis` aggregates per-topic, per-account, dominant-topic, and daily trend
   metrics.
7. `report` writes JSON, Markdown, and CSV outputs for human review.

The core package has no runtime dependency outside the Python standard library.
That keeps the project easy to audit and suitable for small maintainers.

## Why Not Scrape?

Scraping social platforms can violate terms of service and can create privacy
risks. The project starts with exports and official API integration points so
users can run analysis on data they are allowed to process.

## Sentiment Model

The current scorer is lexicon-based. It is not meant to replace careful review.
It is useful for triage because it is deterministic, explainable, and easy to
test. Future versions may add optional ML-backed scoring behind a clearly marked
adapter.

## Report Outputs

- `report.json` is the canonical machine-readable result.
- `report.md` is the human review summary.
- `review_queue.csv` is the spreadsheet-friendly queue for manual review,
  annotation, and sharing with non-developer collaborators.
- `account_profiles.csv` is the spreadsheet-friendly account summary with
  dominant topic, tone, posting style, expected-topic match, and risk flags.

## Account Relevance Flow

When `--relevant-only` is used, the CLI runs analysis in two passes. The first
pass profiles every loaded account and finds accounts whose dominant topic meets
the requested `--focus-topic` and `--min-topic-share`. The second pass rebuilds
the report from only those accounts, while preserving filter metadata in
`report.json` and `report.md`.
