#!/usr/bin/env python3
"""Build a compact, redacted digest of the user's own prompts from Claude Code
session transcripts, grouped by project and sampled evenly over time.

Keeps only text the user typed. Drops tool results, system/command wrappers,
subagent (sidechain) turns and pasted blocks. Redacts emails, secrets and long
numbers. Standard library only.
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

REDACTIONS = [
    (re.compile(r"-----BEGIN [A-Z ]+-----.*?-----END [A-Z ]+-----", re.S), "[KEY]"),
    (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"), "[EMAIL]"),
    (re.compile(r"\b(sk|pk|rk|ghp|gho|ghs|github_pat|xox[abp]|AKIA|AIza)[-_A-Za-z0-9]{12,}\b"), "[SECRET]"),
    (re.compile(r"(?i)\b(password|passwd|pwd|token|secret|api[_-]?key)\s*[:=]\s*\S+"), r"\1=[SECRET]"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}\b"), "[JWT]"),
    (re.compile(r"\b[A-Fa-f0-9]{32,}\b"), "[HEX]"),
    (re.compile(r"\+?\d[\d \-]{9,}\d"), "[NUMBER]"),
    (re.compile(r"https?://\S+"), "[URL]"),
]
SKIP_PREFIXES = (
    "<command-", "<local-command", "<system-reminder", "<user-prompt-submit-hook",
    "Caveat:", "[Request interrupted", "<task-notification", "<bash-",
)
PASTED = re.compile(r"<pasted_content[^>]*>.*?</pasted_content[^>]*>", re.S)


def claude_home() -> Path:
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(env).expanduser() if env else Path.home() / ".claude"


def redact(text: str) -> str:
    for rx, repl in REDACTIONS:
        text = rx.sub(repl, text)
    return text


def user_text(rec: dict):
    if rec.get("type") != "user" or rec.get("isSidechain") or rec.get("isMeta"):
        return None
    content = (rec.get("message") or {}).get("content")
    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        parts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        if not parts:
            return None  # tool results only
        text = "\n".join(parts)
    else:
        return None
    text = PASTED.sub("[PASTED]", text).strip()
    if not text or text.startswith(SKIP_PREFIXES):
        return None
    return text


def sample_evenly(items: list, k: int) -> list:
    if len(items) <= k:
        return items
    step = len(items) / k
    return [items[int(i * step)] for i in range(k)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--claude-home")
    ap.add_argument("--out", required=True)
    ap.add_argument("--since", help="YYYY-MM-DD, ignore older prompts")
    ap.add_argument("--max-per-project", type=int, default=60)
    ap.add_argument("--max-chars", type=int, default=300, help="truncate each prompt")
    ap.add_argument("--max-total-chars", type=int, default=200_000)
    ap.add_argument("--exclude-project", action="append", default=[],
                    help="skip projects whose path contains this substring (repeatable)")
    args = ap.parse_args()

    home = Path(args.claude_home).expanduser() if args.claude_home else claude_home()
    projects_dir = home / "projects"
    if not projects_dir.is_dir():
        print(f"No projects folder in {home}", file=sys.stderr)
        return 1

    by_project = defaultdict(list)  # project label -> [(timestamp, session, text)]
    sessions_per_project = defaultdict(set)
    for transcript in sorted(projects_dir.glob("*/*.jsonl")):
        label = None
        try:
            with transcript.open(encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    try:
                        rec = json.loads(line)
                    except ValueError:
                        continue
                    if label is None and isinstance(rec.get("cwd"), str):
                        label = rec["cwd"]
                    text = user_text(rec)
                    if text is None:
                        continue
                    ts = (rec.get("timestamp") or "")[:10]
                    if args.since and ts and ts < args.since:
                        continue
                    by_project[label or transcript.parent.name].append((ts, transcript.stem, text))
                    sessions_per_project[label or transcript.parent.name].add(transcript.stem)
        except OSError:
            continue

    excluded = [p for p in by_project if any(x in p for x in args.exclude_project)]
    for p in excluded:
        del by_project[p]

    ordered = sorted(by_project.items(), key=lambda kv: -len(kv[1]))
    lines = [
        "# Session digest",
        "",
        "User prompts only, truncated and redacted, sampled evenly over time. "
        "Projects ordered by number of prompts.",
        "",
        f"Projects: {len(ordered)}. Excluded by request: {len(excluded)}.",
        "",
    ]
    total = 0
    for label, items in ordered:
        items.sort(key=lambda x: x[0])
        dates = [d for d, _, _ in items if d]
        header = (f"## {Path(label).name or label}\n\npath: `{label}` | sessions: "
                  f"{len(sessions_per_project[label])} | prompts: {len(items)} | "
                  f"range: {dates[0] if dates else '?'} .. {dates[-1] if dates else '?'}\n")
        lines.append(header)
        for ts, _, text in sample_evenly(items, args.max_per_project):
            one = redact(" ".join(text.split()))
            if len(one) > args.max_chars:
                one = one[: args.max_chars].rstrip() + "..."
            entry = f"- {ts} {one}"
            total += len(entry)
            if total > args.max_total_chars:
                lines.append("\n_Digest truncated: total character budget reached._")
                break
            lines.append(entry)
        if total > args.max_total_chars:
            break
        lines.append("")

    out = Path(args.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(out, 0o600)
    except OSError:
        pass
    n = sum(len(v) for v in by_project.values())
    print(f"Digest written to {out} ({n} prompts from {len(ordered)} projects, {total} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
