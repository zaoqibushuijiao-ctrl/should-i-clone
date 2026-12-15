# Changelog

## 0.1.1 — 2026-12-15

- Fix a real-world misjudgment found by testing 10 trending repos: agent
  skill packs (for Claude Code / Codex / Cursor) were scored as phone-ready
  because a homepage/landing page counted as a web version. A homepage alone
  no longer counts as hosted; skill packs are detected (topics, SKILL.md,
  install paths) and scored low for iphone-only/beginner but high for the
  ai-agent profile, with an explanation. Repos over ~500 MB now warn about
  clone size and suggest a shallow clone. Web version mirrors the fix.

## 0.1.0 — 2026-12-15

- First release: five profiles (beginner / iphone-only / low-budget /
  developer / ai-agent), five scoring dimensions, safety and hidden-cost
  warnings, text/Markdown/JSON output, Chinese and English.
