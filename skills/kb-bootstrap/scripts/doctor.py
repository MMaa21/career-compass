#!/usr/bin/env python3
"""Check that the environment is ready for Career Compass and print a short
report (JSON with --json). Reads only metadata. Standard library only.
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path


def claude_home() -> Path:
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(env).expanduser() if env else Path.home() / ".claude"


def check(home_override=None, cc_home=None) -> dict:
    ch = Path(home_override).expanduser() if home_override else claude_home()
    cc = Path(cc_home).expanduser() if cc_home else Path.home() / ".career-compass"
    results = []

    def add(name, ok, detail, level="error"):
        results.append({"check": name, "status": "ok" if ok else level, "detail": detail})

    add("python", sys.version_info >= (3, 9), f"Python {sys.version.split()[0]}")
    add("claude_home", ch.is_dir(), str(ch))

    projects = list((ch / "projects").glob("*")) if (ch / "projects").is_dir() else []
    sessions = list((ch / "projects").glob("*/*.jsonl")) if projects else []
    add("sessions", bool(sessions), f"{len(projects)} projects, {len(sessions)} sessions", "warning")

    mem = []
    if (ch / "CLAUDE.md").is_file():
        mem.append(ch / "CLAUDE.md")
    mem += list((ch / "projects").glob("*/memory/*.md")) if projects else []
    add("memory_files", bool(mem), f"{len(mem)} memory files", "warning")

    try:
        cc.mkdir(parents=True, exist_ok=True)
        probe = cc / ".write-test"
        probe.write_text("ok")
        probe.unlink()
        add("data_home_writable", True, str(cc))
    except OSError as e:
        add("data_home_writable", False, f"{cc}: {e}")

    state = {}
    sp = cc / "state.json"
    if sp.is_file():
        try:
            state = json.loads(sp.read_text(encoding="utf-8"))
        except ValueError:
            add("state", False, "state.json is not valid JSON", "warning")
    assessments = sorted(p.name for p in (cc / "assessments").glob("*") if p.is_dir()) if (cc / "assessments").is_dir() else []

    add("git", shutil.which("git") is not None, "needed only for the optional git source", "warning")
    opener = next((c for c in ("open", "xdg-open", "wslview", "explorer.exe") if shutil.which(c)), None)
    add("browser_opener", opener is not None, opener or "none found: open report.html manually", "warning")

    ready = all(r["status"] != "error" for r in results)
    return {
        "ready": ready,
        "phase": state.get("phase", "none"),
        "lang": state.get("lang"),
        "assessments": assessments,
        "opener": opener,
        "checks": results,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--claude-home")
    ap.add_argument("--data-home", help="override ~/.career-compass")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    r = check(args.claude_home, args.data_home)
    if args.json:
        print(json.dumps(r, indent=2))
    else:
        icon = {"ok": "[ok]", "warning": "[!!]", "error": "[XX]"}
        for c in r["checks"]:
            print(f"{icon[c['status']]} {c['check']}: {c['detail']}")
        print(f"phase: {r['phase']} | assessments: {len(r['assessments'])} | ready: {r['ready']}")
    return 0 if r["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
