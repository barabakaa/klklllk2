# Maintenance Plan

This is the proposed maintenance routine for the project.

## Weekly

- Review new issues.
- Reproduce bug reports with a small fixture.
- Label issues as `bug`, `docs`, `data-format`, `good-first-issue`, or
  `security`.
- Convert repeated support questions into docs or validation warnings.

## Per Pull Request

- Require tests for behavior changes.
- Check that fixtures do not include private data.
- Run `python -m unittest discover -s tests`.
- Run `klklllk2 validate --input examples/sample_posts.csv --topics examples/topics.toml`.
- Review report output for clarity and deterministic ordering.

## Per Release

- Update `CHANGELOG.md`.
- Run tests on supported Python versions.
- Re-run the sample report from `examples/sample_posts.csv`.
- Confirm README commands still work.
- Check `review_queue.csv` opens cleanly in spreadsheet tools.
