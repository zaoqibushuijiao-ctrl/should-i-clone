# should-i-clone

**Should YOU clone this GitHub repo? A fit check for your setup, not just a star count.**

Chinese README: README.zh-CN.md

You saw a cool project on X, Douyin/TikTok, or a blog. It has 30k stars.
But can *you* actually run it? You only have a phone. Or you're a beginner.
Or the "free" tool needs a paid API key and a GPU.

`should-i-clone` answers that in seconds, with deterministic checks —
no AI key, no account, standard-library-only Python.

    should-i-clone psf/black --profile beginner
    should-i-clone owner/repo --profile iphone-only --lang zh
    should-i-clone owner/repo --profile low-budget --format markdown

## Profiles

| Profile | Who it's for |
|---|---|
| `beginner` | New to coding; docs and easy install matter most |
| `iphone-only` | No computer — only a web/hosted version really works |
| `low-budget` | API keys, paid plans and GPU requirements hurt your score |
| `developer` | You can build from source; activity and popularity matter |
| `ai-agent` | You're handing the repo to an AI coding assistant to install |

## What it checks

- **Popularity** — stars/forks, log-scaled
- **Activity** — last push, archived status
- **Docs** — README length, quick-start section, screenshots, homepage
- **Install ease** — pip/npm/brew/Docker/binary release/web version, judged against your profile
- **Safety & hidden costs** — curl-pipe-bash installers, missing license, API keys, GPU/CUDA, paid plans

Output: a 0-100 score, a plain verdict (CLONE IT / TRY IT / SKIP FOR NOW),
the reasons, and concrete next steps. Text, Markdown, or JSON.

## Install

    pipx install should-i-clone   # once published to PyPI
    # or from source:
    git clone <this-repo> && cd should-i-clone && pip install -e .

Requires Python 3.10+. No dependencies.
Unauthenticated GitHub API allows ~60 requests/hour; set GITHUB_TOKEN to raise it.

Try it offline:

    should-i-clone --demo --lang zh

## Why not just ask an AI / look at stars?

Stars tell you a project is popular, not that it fits *your* phone, budget,
or skill level. AI answers vary run to run and cost money. This tool is
deterministic, explainable (every point comes from a named signal), free,
and works in Chinese and English.

## Roadmap

- [ ] Compare two repos side by side
- [ ] Batch-check a list of repos you saved from social media
- [ ] Web version (paste a link on your phone, get the verdict)
- [ ] More signals: contributor count, issue response time, release cadence
- [ ] MCP server so AI assistants can call it before installing things for you

## Contributing

Issues and PRs welcome — especially new signals, better scoring, and
translations. See CONTRIBUTING.md.
Run tests with: python -m unittest discover -s tests

## License

MIT

📖 Chinese tutorial: [TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md) · Web version: https://zaoqibushuijiao-ctrl.github.io/should-i-clone/
