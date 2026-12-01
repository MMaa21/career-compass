"""Tests for the helper scripts. Run with: python3 -m unittest discover tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "skills" / "kb-bootstrap" / "scripts"
RV = ROOT / "skills" / "report-visual"
sys.path.insert(0, str(KB))
sys.path.insert(0, str(RV / "scripts"))

import extract_sessions  # noqa: E402
import render  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)


def fake_claude_home(base: Path) -> Path:
    home = base / ".claude"
    proj = home / "projects" / "-work-acme"
    (proj / "memory").mkdir(parents=True)
    (home / "CLAUDE.md").write_text("I am a data analyst.")
    (proj / "memory" / "MEMORY.md").write_text("Uses dbt daily.")
    lines = [
        {"type": "user", "cwd": "/work/acme", "timestamp": "2026-03-01T10:00:00Z",
         "message": {"role": "user", "content": "Write a SQL query for churn, my email is a.b@acme.com"}},
        {"type": "user", "cwd": "/work/acme", "timestamp": "2026-03-01T10:01:00Z",
         "message": {"role": "user", "content": [{"type": "tool_result", "content": "secret output"}]}},
        {"type": "user", "cwd": "/work/acme", "timestamp": "2026-03-02T10:00:00Z",
         "message": {"role": "user", "content": "<system-reminder>ignore me</system-reminder>"}},
        {"type": "user", "cwd": "/work/acme", "timestamp": "2026-03-03T10:00:00Z", "isSidechain": True,
         "message": {"role": "user", "content": "subagent prompt"}},
        {"type": "user", "cwd": "/work/acme", "timestamp": "2026-04-01T10:00:00Z",
         "message": {"role": "user", "content": [{"type": "text", "text": "Use key sk-abcdefghijklmnopqrstu please"}]}},
        {"type": "assistant", "timestamp": "2026-04-01T10:00:05Z", "message": {"role": "assistant", "content": "ok"}},
    ]
    (proj / "s1.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\nnot json\n")
    return home


class ExtractTests(unittest.TestCase):
    def test_redact(self):
        out = extract_sessions.redact("mail x.y@z.it key ghp_abcdefghijklmnop1234 pwd: hunter2 https://a.b/c")
        for leaked in ("x.y@z.it", "ghp_abcdefghijklmnop1234", "hunter2", "https://a.b/c"):
            self.assertNotIn(leaked, out)

    def test_digest_keeps_only_user_prompts(self):
        with tempfile.TemporaryDirectory() as t:
            home = fake_claude_home(Path(t))
            out = Path(t) / "digest.md"
            r = run(KB / "extract_sessions.py", "--claude-home", home, "--out", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            text = out.read_text()
            self.assertIn("SQL query for churn", text)
            self.assertIn("[EMAIL]", text)
            self.assertIn("[SECRET]", text)
            for leaked in ("secret output", "ignore me", "subagent prompt", "a.b@acme.com"):
                self.assertNotIn(leaked, text)

    def test_exclude_project(self):
        with tempfile.TemporaryDirectory() as t:
            home = fake_claude_home(Path(t))
            out = Path(t) / "digest.md"
            run(KB / "extract_sessions.py", "--claude-home", home, "--out", out, "--exclude-project", "acme")
            self.assertNotIn("churn", out.read_text())


class ScanTests(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as t:
            home = fake_claude_home(Path(t))
            r = run(KB / "scan_sources.py", "--claude-home", home)
            self.assertEqual(r.returncode, 0, r.stderr)
            inv = json.loads(r.stdout)
            self.assertEqual(inv["totals"]["projects"], 1)
            self.assertEqual(inv["totals"]["prompts"], 2)
            self.assertEqual(inv["projects"][0]["path"], "/work/acme")
            self.assertEqual(inv["totals"]["memory_files"], 2)
            self.assertNotIn("churn", r.stdout)

    def test_doctor(self):
        with tempfile.TemporaryDirectory() as t:
            home = fake_claude_home(Path(t))
            r = run(KB / "doctor.py", "--claude-home", home, "--data-home", Path(t) / "cc", "--json")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertTrue(json.loads(r.stdout)["ready"])


class RenderTests(unittest.TestCase):
    def examples(self):
        return sorted((ROOT / "examples").glob("*.json"))

    def test_examples_are_valid(self):
        self.assertTrue(self.examples())
        for ex in self.examples():
            errors, _ = render.validate(json.loads(ex.read_text()))
            self.assertEqual(errors, [], ex.name)

    def test_examples_have_all_labels(self):
        for ex in self.examples():
            labels = json.loads(ex.read_text())["labels"]
            missing = [k for k in render.REQUIRED_LABELS if k not in labels]
            self.assertEqual(missing, [], ex.name)

    def test_quadrant_rule(self):
        self.assertEqual(render.expected_quadrant(4, 80), "amplify")
        self.assertEqual(render.expected_quadrant(4, 20), "double_down")
        self.assertEqual(render.expected_quadrant(1, 80), "delegate")
        self.assertEqual(render.expected_quadrant(1, 20), "develop")

    def test_invalid_map_fails(self):
        bad = {"meta": {"date": "2026-01-01", "lang": "en"}, "areas": [{"id": "a"}],
               "skills": [{"id": "x", "area": "zzz", "level": 9}]}
        errors, _ = render.validate(bad)
        self.assertTrue(any("area" in e for e in errors))
        self.assertTrue(any("level" in e for e in errors))

    def test_render_and_share(self):
        ex = ROOT / "examples" / "marketing-manager-it.json"
        with tempfile.TemporaryDirectory() as t:
            full, shared = Path(t) / "r.html", Path(t) / "s.html"
            self.assertEqual(run(RV / "scripts" / "render.py", "--data", ex, "--out", full).returncode, 0)
            self.assertEqual(run(RV / "scripts" / "render.py", "--data", ex, "--share", "--out", shared).returncode, 0)
            self.assertNotIn("__COMPASS_DATA__", full.read_text())
            self.assertIn("Messaging framework", full.read_text())
            self.assertNotIn("Messaging framework", shared.read_text())
            self.assertIn('"shared": true', shared.read_text())

    def test_script_close_tag_is_escaped(self):
        ex = json.loads((ROOT / "examples" / "marketing-manager-it.json").read_text())
        ex["summary"]["headline"] = "</script><script>alert(1)</script>"
        with tempfile.TemporaryDirectory() as t:
            data, out = Path(t) / "d.json", Path(t) / "r.html"
            data.write_text(json.dumps(ex))
            run(RV / "scripts" / "render.py", "--data", data, "--out", out)
            self.assertEqual(out.read_text().count("</script>"), 1)


if __name__ == "__main__":
    unittest.main()
