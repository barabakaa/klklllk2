# Security Policy

## Supported Versions

The project is currently pre-1.0. Security fixes should target `main`.

## Reporting a Vulnerability

Open a private report if GitHub security advisories are enabled, or open a
minimal public issue if the report does not expose secrets or personal data.

## Data Handling

- Do not commit API tokens, bearer tokens, cookies, or `.env` files.
- Prefer exported datasets, synthetic fixtures, or official API access.
- Reports should avoid unnecessary personal data and should be reviewed before
  public sharing.
- The optional X API adapter reads tokens from environment variables and does
  not persist them.

