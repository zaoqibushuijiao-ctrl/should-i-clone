# Contributing

Thanks for helping! Good first contributions:

- **New signals** — a check that would have saved you from a bad clone
  (add it in should_i_clone/core.py with a test in tests/test_core.py)
- **Scoring tweaks** — open an issue with a repo where the verdict feels
  wrong for a profile, and say why
- **Translations** — verdict/reason strings live in core.py and cli.py

Run tests before submitting: python -m unittest discover -s tests -v

Keep it standard-library only and deterministic: no AI calls, no scraping
beyond the public GitHub API.
