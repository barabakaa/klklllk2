# Report Schema

`report.json` is the canonical output. The schema is intentionally stable and
plain JSON so downstream tools can consume it without a database.

## Top-Level Fields

- `generated_at`: UTC timestamp for the analysis run.
- `source_posts`: number of loaded posts after empty text rows are removed.
- `matched_posts`: unique posts that matched at least one topic.
- `unmatched_posts`: posts that matched no topic.
- `filter`: active focus-topic and relevance-filter metadata, when used.
- `account_database`: loaded-account coverage summary, when an account database
  is supplied.
- `topics`: per-topic summary.
- `accounts`: per-account summary across matched topic hits.
- `account_profiles`: richer per-account profile rows. This mirrors `accounts`
  for backward readability while making the newer contract explicit.
- `daily_trend`: daily topic trend rows.
- `posts`: review queue with source text and sentiment details.

## Topic Summary

Each topic row includes:

- `name`
- `posts`
- `average_score`
- `labels`
- `top_accounts`
- `top_terms`

## Account Profiles

Each account profile includes:

- account metadata: `account`, `display_name`, `group`, `priority`,
  `expected_topics`
- relevance fields: `dominant_topic`, `dominant_topic_share`,
  `relevant_to_focus`, `expected_topic_match`
- behavioral fields: `tone`, `posting_style`, `characterization`
- metrics: `posts`, `topic_hits`, `average_score`, `labels`, `top_topics`
- review flags: `risk_flags`

`account_profiles.csv` flattens these rows for spreadsheet review.

## Review Queue

Each post row includes:

- source fields: `id`, `account`, `created_at`, `url`, `text`
- matching fields: `topic`, `matched_terms`
- sentiment fields: `score`, `label`, `positive_hits`, `negative_hits`,
  `token_count`

`review_queue.csv` flattens the review queue for spreadsheet tools.
