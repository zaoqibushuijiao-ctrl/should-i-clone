"""Core analysis for should-i-clone.

Deterministic, standard-library only, no AI key required.
The question this tool answers is not "is this a good repo in the abstract?"
but "should *this* person, with *this* setup, clone it?"
"""

from __future__ import annotations

import json
import math
import re
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

PROFILES = ("beginner", "iphone-only", "low-budget", "developer", "ai-agent")

# How much each dimension matters per profile (weights sum to 1.0).
PROFILE_WEIGHTS = {
    "beginner":    {"popularity": 0.15, "activity": 0.15, "docs": 0.25, "install": 0.30, "safety": 0.15},
    "iphone-only": {"popularity": 0.10, "activity": 0.10, "docs": 0.20, "install": 0.45, "safety": 0.15},
    "low-budget":  {"popularity": 0.15, "activity": 0.15, "docs": 0.20, "install": 0.30, "safety": 0.20},
    "developer":   {"popularity": 0.20, "activity": 0.25, "docs": 0.15, "install": 0.20, "safety": 0.20},
    "ai-agent":    {"popularity": 0.15, "activity": 0.20, "docs": 0.30, "install": 0.20, "safety": 0.15},
}

INSTALL_PATTERNS = {
    "docker": r"docker\s+(run|compose|pull)|docker-compose",
    "pip": r"pipx?\s+install|uv\s+(tool\s+)?install|uvx\s+",
    "npm": r"npm\s+(install|i)\s+(-g\s+)?|npx\s+|pnpm\s+(add|dlx)|yarn\s+(add|global)",
    "brew": r"brew\s+install",
    "cargo": r"cargo\s+install",
    "go": r"go\s+install",
    "binary_release": r"releases?/(latest|download)|download.*\.(exe|dmg|appimage|deb|rpm|msi)",
    "web_demo": r"try\s+(it\s+)?(online|in\s+your\s+browser)|live\s+demo|在线体验|在线试用",
    "hosted": r"sign\s+up|get\s+started\s+at|hosted\s+version|cloud\s+version|网页版|在线版",
}

ROOT_FILE_SIGNALS = {
    "Dockerfile": "docker",
    "docker-compose.yml": "docker",
    "docker-compose.yaml": "docker",
    "compose.yml": "docker",
    "pyproject.toml": "python",
    "setup.py": "python",
    "requirements.txt": "python",
    "package.json": "node",
    "Cargo.toml": "rust",
    "go.mod": "go",
    "Makefile": "make",
    "flake.nix": "nix",
    ".devcontainer": "devcontainer",
    "devcontainer.json": "devcontainer",
}


@dataclass
class RepoData:
    full_name: str
    description: str = ""
    homepage: str = ""
    stars: int = 0
    forks: int = 0
    open_issues: int = 0
    language: str = ""
    license_spdx: str = ""
    archived: bool = False
    is_fork: bool = False
    topics: list = field(default_factory=list)
    created_at: str = ""
    pushed_at: str = ""
    size_kb: int = 0
    readme: str = ""
    root_files: list = field(default_factory=list)
    has_releases: bool = False
    latest_release_at: str = ""


@dataclass
class Report:
    repo: str
    profile: str
    score: int
    verdict: str  # clone | try-with-help | skip-for-now
    dimensions: dict
    install_methods: list
    pros: list
    cons: list
    warnings: list
    next_steps: list
    facts: dict

    def to_dict(self) -> dict:
        return asdict(self)


def parse_repo_ref(ref: str) -> tuple[str, str]:
    """Accept owner/repo, a GitHub URL, or a git@ SSH remote."""
    ref = ref.strip()
    m = re.search(r"github\.com[/:]([\w.-]+)/([\w.-]+?)(?:\.git)?(?:[/?#]|$)", ref)
    if m:
        return m.group(1), m.group(2)
    m = re.fullmatch(r"([\w.-]+)/([\w.-]+?)(?:\.git)?", ref)
    if m:
        return m.group(1), m.group(2)
    raise ValueError(f"Cannot parse repository reference: {ref!r} (expected owner/repo or a GitHub URL)")


def _get_json(url: str, token: str = "") -> dict | list:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "should-i-clone"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _get_text(url: str, token: str = "") -> str:
    headers = {"Accept": "application/vnd.github.raw+json", "User-Agent": "should-i-clone"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def fetch_repo(owner: str, name: str, token: str = "") -> RepoData:
    base = f"https://api.github.com/repos/{owner}/{name}"
    meta = _get_json(base, token)
    data = RepoData(
        full_name=meta.get("full_name", f"{owner}/{name}"),
        description=meta.get("description") or "",
        homepage=meta.get("homepage") or "",
        stars=meta.get("stargazers_count", 0),
        forks=meta.get("forks_count", 0),
        open_issues=meta.get("open_issues_count", 0),
        language=meta.get("language") or "",
        license_spdx=((meta.get("license") or {}).get("spdx_id") or ""),
        archived=bool(meta.get("archived")),
        is_fork=bool(meta.get("fork")),
        topics=meta.get("topics") or [],
        created_at=meta.get("created_at") or "",
        pushed_at=meta.get("pushed_at") or "",
        size_kb=meta.get("size", 0),
    )
    try:
        data.readme = _get_text(f"{base}/readme", token)
    except (urllib.error.HTTPError, urllib.error.URLError):
        data.readme = ""
    try:
        contents = _get_json(f"{base}/contents", token)
        if isinstance(contents, list):
            data.root_files = [c.get("name", "") for c in contents]
    except (urllib.error.HTTPError, urllib.error.URLError):
        pass
    try:
        releases = _get_json(f"{base}/releases?per_page=1", token)
        if isinstance(releases, list) and releases:
            data.has_releases = True
            data.latest_release_at = releases[0].get("published_at") or ""
    except (urllib.error.HTTPError, urllib.error.URLError):
        pass
    return data


def _days_since(iso: str, now: datetime | None = None) -> int | None:
    if not iso:
        return None
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None
    now = now or datetime.now(timezone.utc)
    return max(0, (now - dt).days)


def _clamp(x: float) -> int:
    return int(round(max(0.0, min(100.0, x))))


def analyze(data: RepoData, profile: str = "beginner", lang: str = "en",
            now: datetime | None = None) -> Report:
    if profile not in PROFILES:
        raise ValueError(f"Unknown profile {profile!r}; choose from {PROFILES}")
    zh = lang.startswith("zh")
    t = (lambda en, cn: cn if zh else en)

    readme = data.readme or ""
    low = readme.lower()
    pros: list[str] = []
    cons: list[str] = []
    warnings: list[str] = []

    # --- install methods -------------------------------------------------
    methods = [name for name, pat in INSTALL_PATTERNS.items() if re.search(pat, low)]
    for fname in data.root_files:
        sig = ROOT_FILE_SIGNALS.get(fname)
        if sig == "docker" and "docker" not in methods:
            methods.append("docker")
    if data.has_releases and "binary_release" not in methods:
        methods.append("binary_release")
    # NOTE: a homepage field alone is usually just a landing page, not a
    # usable web app, so it does not count as "hosted" by itself.

    # --- agent skill pack? ---------------------------------------------------
    # Many trending repos are "skills" for coding agents (Claude Code, Codex,
    # Cursor...): prompt/rule packs an agent loads, not an app a person runs.
    haystack = " ".join([data.description or "", " ".join(data.topics or []), low])
    agent_skill = bool(
        "SKILL.md" in data.root_files
        or re.search(r"agent[- ]skills?|claude[- ]skills?|ai[- ]skills?", haystack)
        or re.search(r"skills?\s+for\s+(claude code|codex|cursor|copilot|"
                     r"coding agents?|ai agents?)", haystack)
        or re.search(r"npx\s+skills\s+add|\.claude/skills|\.codex/skills|"
                     r"\.cursor/skills", low)
    )
    if agent_skill and "agent_skill" not in methods:
        methods.append("agent_skill")

    # --- popularity --------------------------------------------------------
    pop = _clamp(28 * math.log10(data.stars + 1) + 10 * math.log10(data.forks + 1))
    if data.stars >= 1000:
        pros.append(t(f"{data.stars:,} stars — lots of people already use this",
                      f"{data.stars:,} Star，已经有很多人用了"))
    elif data.stars < 20:
        cons.append(t(f"Only {data.stars} stars — very few users so far, expect rough edges",
                      f"只有 {data.stars} Star，用的人还很少，可能有坑"))

    # --- activity ----------------------------------------------------------
    push_days = _days_since(data.pushed_at, now)
    if data.archived:
        activity = 0
        warnings.append(t("Repository is archived — the author has stopped maintaining it",
                          "仓库已归档，作者不再维护了"))
    elif push_days is None:
        activity = 30
    elif push_days <= 30:
        activity = 100
        pros.append(t(f"Actively maintained (last push {push_days}d ago)",
                      f"还在活跃维护（{push_days} 天前有提交）"))
    elif push_days <= 90:
        activity = 80
    elif push_days <= 365:
        activity = 50
        cons.append(t(f"No push in {push_days} days — maintenance may be slowing down",
                      f"已经 {push_days} 天没提交，维护可能变慢了"))
    else:
        activity = 15
        warnings.append(t(f"No push in {push_days} days — possibly abandoned",
                          f"已经 {push_days} 天没提交，可能已经弃坑"))

    # --- docs --------------------------------------------------------------
    docs = 0
    if len(readme) > 8000:
        docs += 35
    elif len(readme) > 3000:
        docs += 28
    elif len(readme) > 800:
        docs += 18
    elif readme:
        docs += 8
        cons.append(t("README is very short", "README 很短，说明不够"))
    else:
        cons.append(t("No README found", "没有 README"))
    if re.search(r"quick\s*start|getting\s+started|installation|install|快速开始|安装", low):
        docs += 25
    else:
        cons.append(t("No clear install / quick-start section in the README",
                      "README 里没有清楚的安装/快速开始章节"))
    if re.search(r"!\[|screenshot|demo\.gif|演示|截图", low):
        docs += 15
    if data.description:
        docs += 10
    if data.homepage:
        docs += 10
    if re.search(r"[\u4e00-\u9fff]", readme):
        docs += 5
        if zh:
            pros.append("有中文文档")
    docs = _clamp(docs)

    # --- install ease --------------------------------------------------------
    easy = {"web_demo", "hosted", "binary_release", "brew", "pip", "npm"}
    medium = {"docker", "cargo", "go"}
    install = 10
    if methods:
        install = 45 + 12 * len([m for m in methods if m in easy]) + 6 * len([m for m in methods if m in medium])
    else:
        cons.append(t("No recognizable install method — you may have to build from source",
                      "看不出明确的安装方式，可能要自己从源码编译"))
    if "web_demo" in methods or "hosted" in methods:
        pros.append(t("There is a web/hosted version — you can try it without installing",
                      "有网页版/在线版，不用装就能先试"))
    if agent_skill:
        if profile == "ai-agent":
            install = max(install, 85)
            pros.append(t("This is a skill pack for coding agents — exactly what "
                          "an AI assistant can install and use for you",
                          "这是给 AI 编程助手用的技能包，正好可以让你的 AI 助手装上替你用"))
        elif profile == "iphone-only":
            install = min(install, 25)
            cons.append(t("This is a skill pack for coding agents (Claude Code / "
                          "Codex / Cursor), not an app — it cannot run on an iPhone "
                          "alone, but an AI assistant with a computer can use it for you",
                          "这是给 AI 编程助手（Claude Code / Codex / Cursor）用的技能包，"
                          "不是手机 App，光靠 iPhone 用不了；但可以让有电脑的 AI 助手装上替你用"))
        elif profile == "beginner":
            install = min(install, 45)
            cons.append(t("This is a skill pack for coding agents, not a standalone "
                          "app — you need Claude Code / Codex / Cursor or similar first",
                          "这是给 AI 编程助手用的技能包，不是独立应用，"
                          "需要先有 Claude Code / Codex / Cursor 之类的工具"))
    if data.size_kb >= 500_000:
        warnings.append(t(f"Repository is about {data.size_kb/1024:.0f} MB — a full clone "
                          "is heavy on data and storage; use a shallow clone "
                          "(git clone --depth 1) or the web version",
                          f"仓库约 {data.size_kb/1024:.0f} MB，完整 clone 很吃流量和空间；"
                          "建议浅克隆（git clone --depth 1）或先用网页版"))
        if profile in ("iphone-only", "low-budget"):
            install -= 15
    if profile == "iphone-only" and not agent_skill:
        if "web_demo" in methods or "hosted" in methods:
            install = max(install, 85)
        else:
            install = min(install, 25)
            cons.append(t("No web version found — this cannot run on an iPhone alone; "
                          "you need a computer, a cloud server, or an AI assistant with one",
                          "没找到网页版——光靠 iPhone 跑不了，需要电脑、云服务器，"
                          "或者一个有电脑的 AI 助手替你跑"))
    install = _clamp(install)

    # --- safety & hidden costs ----------------------------------------------
    safety = 100
    if re.search(r"curl[^|\n]*\|\s*(sudo\s+)?(bash|sh)|wget[^|\n]*\|\s*(bash|sh)", low):
        safety -= 35
        warnings.append(t("Install instructions pipe a remote script straight into your shell "
                          "(curl | bash) — read the script before running it",
                          "安装方式是 curl | bash 直接执行远程脚本，跑之前先看一眼脚本内容"))
    if not data.license_spdx or data.license_spdx == "NOASSERTION":
        safety -= 25
        warnings.append(t("No clear open-source license — legally you may not reuse this code",
                          "没有明确的开源许可证，法律上你未必能使用这份代码"))
    needs_api_key = bool(re.search(r"api[ _-]?key|access token|secret key", low))
    if needs_api_key:
        safety -= 10
        cons.append(t("Needs an API key — check what that service costs before you commit",
                      "需要 API Key，先确认那个服务要花多少钱"))
        if profile == "low-budget":
            safety -= 15
    if re.search(r"\bcuda\b|gpu required|nvidia|显存|显卡", low):
        safety -= 15
        cons.append(t("Mentions GPU/CUDA — may need a graphics card to run well",
                      "提到 GPU/CUDA，可能需要显卡才能跑得动"))
    if re.search(r"pricing|paid plan|subscription|付费|订阅|收费", low):
        cons.append(t("Mentions paid plans/pricing — the free tier may be limited",
                      "提到付费/订阅，免费版可能有限制"))
        if profile == "low-budget":
            safety -= 10
    if data.is_fork:
        cons.append(t("This is a fork — check whether the original project is the one you want",
                      "这是个 fork，确认一下原项目是不是你真正想要的"))
    safety = _clamp(safety)

    dimensions = {
        "popularity": pop,
        "activity": _clamp(activity),
        "docs": docs,
        "install": install,
        "safety": safety,
    }
    weights = PROFILE_WEIGHTS[profile]
    score = _clamp(sum(dimensions[k] * weights[k] for k in weights))

    if data.archived or score < 40:
        verdict = "skip-for-now"
    elif profile == "iphone-only" and install <= 25:
        # Popular and well documented does not make it run on a phone.
        verdict = "try-with-help"
    elif score >= 65:
        verdict = "clone"
    else:
        verdict = "try-with-help"

    # --- next steps ----------------------------------------------------------
    steps: list[str] = []
    if verdict == "clone":
        if "web_demo" in methods or "hosted" in methods:
            steps.append(t("Try the web version first; clone only if you need it offline/local",
                           "先用网页版试，确实需要本地跑再 clone"))
        steps.append(t("Clone it, follow the README quick-start exactly, and pin the version that works",
                       "clone 下来，严格按 README 快速开始走，跑通后记下版本号"))
    elif verdict == "try-with-help":
        steps.append(t("Worth trying, but expect setup friction — keep the README open and "
                       "budget an hour, or hand it to an AI coding assistant",
                       "值得试，但安装可能折腾——预留一小时，或者交给 AI 编程助手替你装"))
    else:
        steps.append(t("Skip it for now; look for a maintained alternative or check back later",
                       "先跳过，找个还在维护的替代品，或者过阵子再看"))
    if needs_api_key:
        steps.append(t("Before signing up for the API key, check the free tier and set a spending cap",
                       "注册 API Key 前先看免费额度和价格，并设好消费上限"))

    facts = {
        "description": data.description,
        "homepage": data.homepage,
        "stars": data.stars,
        "forks": data.forks,
        "open_issues": data.open_issues,
        "language": data.language,
        "license": data.license_spdx,
        "archived": data.archived,
        "topics": data.topics,
        "last_push_days_ago": push_days,
        "has_releases": data.has_releases,
        "needs_api_key": needs_api_key,
    }
    return Report(
        repo=data.full_name, profile=profile, score=score, verdict=verdict,
        dimensions=dimensions, install_methods=methods,
        pros=pros, cons=cons, warnings=warnings, next_steps=steps, facts=facts,
    )
