import unittest
from datetime import datetime, timezone

from should_i_clone.core import RepoData, analyze, parse_repo_ref

NOW = datetime(2026, 12, 15, tzinfo=timezone.utc)


def make(**kw):
    base = dict(
        full_name="acme/tool", description="A tool", homepage="",
        stars=5000, forks=400, open_issues=10, language="Python",
        license_spdx="MIT", pushed_at="2026-12-10T00:00:00Z",
        readme="# Tool\n## Quick start\npip install tool\n" + "docs " * 800,
        root_files=["README.md", "pyproject.toml", "LICENSE"],
        has_releases=True,
    )
    base.update(kw)
    return RepoData(**base)


class ParseRefTests(unittest.TestCase):
    def test_owner_repo(self):
        self.assertEqual(parse_repo_ref("psf/black"), ("psf", "black"))

    def test_url(self):
        self.assertEqual(parse_repo_ref("https://github.com/psf/black/tree/main"),
                         ("psf", "black"))

    def test_ssh(self):
        self.assertEqual(parse_repo_ref("git@github.com:psf/black.git"), ("psf", "black"))

    def test_bad(self):
        with self.assertRaises(ValueError):
            parse_repo_ref("not a repo")


class AnalyzeTests(unittest.TestCase):
    def test_healthy_repo_clones(self):
        r = analyze(make(), profile="beginner", now=NOW)
        self.assertEqual(r.verdict, "clone")
        self.assertIn("pip", r.install_methods)

    def test_archived_skips(self):
        r = analyze(make(archived=True), now=NOW)
        self.assertEqual(r.verdict, "skip-for-now")
        self.assertEqual(r.dimensions["activity"], 0)

    def test_iphone_only_needs_web_version(self):
        r = analyze(make(), profile="iphone-only", now=NOW)
        self.assertLessEqual(r.dimensions["install"], 25)
        r2 = analyze(make(homepage="https://example.com",
                          readme=make().readme + "\nTry it online in your browser."),
                     profile="iphone-only", now=NOW)
        self.assertGreaterEqual(r2.dimensions["install"], 85)

    def test_curl_pipe_bash_warns(self):
        r = analyze(make(readme="## Install\ncurl -fsSL https://x.sh | bash\n" + "x " * 500),
                    now=NOW)
        self.assertTrue(any("curl" in w for w in r.warnings))
        self.assertLess(r.dimensions["safety"], 100)

    def test_no_license_warns(self):
        r = analyze(make(license_spdx=""), now=NOW)
        self.assertTrue(any("license" in w.lower() for w in r.warnings))

    def test_api_key_hurts_low_budget_more(self):
        data = make(readme=make().readme + "\nSet your API key in .env")
        dev = analyze(data, profile="developer", now=NOW)
        low = analyze(data, profile="low-budget", now=NOW)
        self.assertLess(low.dimensions["safety"], dev.dimensions["safety"])

    def test_chinese_output(self):
        r = analyze(make(archived=True), lang="zh", now=NOW)
        self.assertTrue(any("归档" in w for w in r.warnings))

    def test_unknown_profile(self):
        with self.assertRaises(ValueError):
            analyze(make(), profile="nope", now=NOW)


if __name__ == "__main__":
    unittest.main()
