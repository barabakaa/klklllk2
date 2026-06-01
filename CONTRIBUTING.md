# Contributing

Thanks for considering a contribution. This project is intentionally small and
maintainer-friendly, so focused changes are preferred.

## Good First Contributions

- Add sample datasets with synthetic or permissioned data.
- Improve topic matching for multilingual text.
- Add tests for sentiment edge cases.
- Improve Markdown report readability.
- Document official API import workflows.

## Development

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
python -m unittest discover -s tests
```

## Pull Request Checklist

- Keep user data out of fixtures unless it is synthetic or explicitly licensed.
- Add or update tests for behavior changes.
- Update README or docs when commands change.
- Keep output deterministic where possible.

