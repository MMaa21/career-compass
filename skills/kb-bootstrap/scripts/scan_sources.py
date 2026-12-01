#!/usr/bin/env python3
"""Inventory the Claude Code memory sources on this machine.

Reads only metadata (paths, sizes, counts, timestamps, project working
directories). It never outputs prompt content. Standard library only.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_sessions import user_text  # noqa: E402  same filter as the digest

MEMORY_NAMES = ("CLAUDE.md", "CLAUDE.local.md", os.path.join(".claude", "CLAUDE.md"))


def claude_home() -> Path:
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(env).expanduser() if env else Path.home() / ".claude"


def iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")


def file_info(p: Path) -> dict:
    st = p.stat()
    return {"path": str(p), "bytes": st.st_size, "modified": iso(st.st_mtime)}


def session_meta(path: Path) -> dict:
    """Return cwd, first/last timestamp and user prompt count for one transcript."""
    cwd, first, last, prompts = None, None, None, 0
    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                ts = rec.get("timestamp")
                if isinstance(ts, str):
                    first = first or ts[:10]
                    last = ts[:10]
                if cwd is None and isinstance(rec.get("cwd"), str):
                    cwd = rec["cwd"]
                if user_text(rec) is not None:
                    prompts += 1
    except OSError:
        pass
    return {"cwd": cwd, "first": first, "last": last, "prompts": prompts}


def scan(home: Path) -> dict:
    out = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "claude_home": str(home),
        "user_memory": [],
        "projects": [],
        "totals": {"projects": 0, "sessions": 0, "prompts": 0, "memory_files": 0},
    }
    for name in ("CLAUDE.md",):
        p = home / name
        if p.is_file():
            out["user_memory"].append(file_info(p))
    rules = home / "rules"
    if rules.is_dir():
        out["user_memory"] += [file_info(p) for p in sorted(rules.rglob("*.md"))]

    projects_dir = home / "projects"
    if projects_dir.is_dir():
        for pdir in sorted(d for d in projects_dir.iterdir() if d.is_dir()):
            sessions = sorted(pdir.glob("*.jsonl"))
            metas = [session_meta(s) for s in sessions]
            cwd = next((m["cwd"] for m in metas if m["cwd"]), None)
            firsts = [m["first"] for m in metas if m["first"]]
            lasts = [m["last"] for m in metas if m["last"]]
            proj = {
                "id": pdir.name,
                "path": cwd,
                "path_exists": bool(cwd and Path(cwd).is_dir()),
                "sessions": len(sessions),
                "prompts": sum(m["prompts"] for m in metas),
                "first": min(firsts) if firsts else None,
                "last": max(lasts) if lasts else None,
                "bytes": sum(s.stat().st_size for s in sessions),
                "auto_memory": [],
                "project_memory": [],
                "is_git": False,
            }
            mem = pdir / "memory"
            if mem.is_dir():
                proj["auto_memory"] = [file_info(p) for p in sorted(mem.rglob("*.md"))]
            if proj["path_exists"]:
                root = Path(cwd)
                proj["is_git"] = (root / ".git").exists()
                for n in MEMORY_NAMES:
                    p = root / n
                    if p.is_file():
                        proj["project_memory"].append(file_info(p))
            out["projects"].append(proj)

    t = out["totals"]
    t["projects"] = len(out["projects"])
    t["sessions"] = sum(p["sessions"] for p in out["projects"])
    t["prompts"] = sum(p["prompts"] for p in out["projects"])
    t["memory_files"] = len(out["user_memory"]) + sum(
        len(p["auto_memory"]) + len(p["project_memory"]) for p in out["projects"]
    )
    dates = [p["first"] for p in out["projects"] if p["first"]]
    ends = [p["last"] for p in out["projects"] if p["last"]]
    t["first"] = min(dates) if dates else None
    t["last"] = max(ends) if ends else None
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--claude-home", help="override the Claude Code config dir")
    ap.add_argument("--out", help="write JSON here instead of stdout")
    args = ap.parse_args()
    home = Path(args.claude_home).expanduser() if args.claude_home else claude_home()
    if not home.is_dir():
        print(f"Claude Code home not found: {home}", file=sys.stderr)
        return 1
    data = json.dumps(scan(home), indent=2, ensure_ascii=False)
    if args.out:
        out = Path(args.out).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(data, encoding="utf-8")
        print(f"Inventory written to {out}")
    else:
        print(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
