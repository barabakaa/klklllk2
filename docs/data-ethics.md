# Data Ethics

`klklllk2` is built for reviewable analysis, not surveillance.

## Acceptable Inputs

- Your own account exports.
- Public datasets that are licensed for analysis.
- Data collected through official APIs within their terms.
- Synthetic fixtures for tests and examples.

## Avoid

- Scraping behind login walls.
- Publishing reports with unnecessary personal data.
- Treating sentiment labels as facts about a person or community.
- Drawing conclusions from tiny samples without saying the sample is tiny.

## Reporting Guidance

Every report should include source counts, matched terms, and enough context for
a human reviewer to challenge the conclusion. The CLI keeps those details in the
review queue by default.

