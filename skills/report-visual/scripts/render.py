#!/usr/bin/env python3
"""Validate a Career Compass skills-map.json and render it into the
self-contained HTML template. Standard library only.

Usage:
  python3 render.py --data skills-map.json --template ../template.html --out report.html
  python3 render.py --data skills-map.json --check   # validate only
  python3 render.py --data skills-map.json --share --out report-share.html
      # shareable copy: no evidence, tasks, quiz-derived notes or method details
"""
import argparse
import json
import sys
from pathlib import Path

TOKEN = "/*__COMPASS_DATA__*/null"
EXPOSURE = {"automate", "augment", "human_core"}
QUADRANTS = {"double_down", "amplify", "delegate", "develop"}
HORIZONS = {"0-2y", "2-5y", "5y+"}
REQUIRED_LABELS = """title generated_on key_insights positioning stat_skills stat_avg_level stat_exposed
stat_emerging radar_title radar_note current target matrix_title matrix_note axis_exposure axis_level
q_double_down q_amplify q_delegate q_develop q_double_down_hint q_amplify_hint q_delegate_hint
q_develop_hint roadmap_title m6 m12 m36 effort effort_low effort_medium effort_high stop_doing_title
emerging_title changes_title previous delta new table_title filter_all skill area level exposure horizon
confidence evidence quadrant exposure_automate exposure_augment exposure_human_core conf_high
conf_medium conf_low method_title disclaimer theme print view_table view_chart shared_note""".split()


def make_shareable(d: dict) -> dict:
    """Return a copy without personal evidence, suitable for sharing with others."""
    d = json.loads(json.dumps(d))
    d.pop("tasks", None)
    for s in d.get("skills") or []:
        s["evidence"] = []
    meta = d.setdefault("meta", {})
    meta["shared"] = True
    meta["method"] = ""
    return d


def expected_quadrant(level: int, score: int) -> str:
    if level >= 3:
        return "amplify" if score >= 50 else "double_down"
    return "delegate" if score >= 50 else "develop"


def validate(d: dict) -> tuple[list, list]:
    errors, warnings = [], []
    meta = d.get("meta") or {}
    for k in ("date", "lang"):
        if not meta.get(k):
            errors.append(f"meta.{k} missing")
    areas = {a.get("id") for a in d.get("areas") or []}
    if len(areas) < 3:
        errors.append("need at least 3 areas")
    skills = d.get("skills") or []
    if not skills:
        errors.append("no skills")
    ids = set()
    for s in skills:
        sid = s.get("id", "?")
        if sid in ids:
            errors.append(f"duplicate skill id {sid}")
        ids.add(sid)
        if s.get("area") not in areas:
            errors.append(f"{sid}: unknown area {s.get('area')}")
        lvl = s.get("level")
        if not isinstance(lvl, int) or not 0 <= lvl <= 5:
            errors.append(f"{sid}: level must be int 0..5")
        tl = s.get("target_level")
        if tl is not None and (not isinstance(tl, int) or not 0 <= tl <= 5):
            errors.append(f"{sid}: target_level must be int 0..5")
        ai = s.get("ai")
        if ai:
            if ai.get("exposure") not in EXPOSURE:
                errors.append(f"{sid}: ai.exposure invalid")
            sc = ai.get("score")
            if not isinstance(sc, int) or not 0 <= sc <= 100:
                errors.append(f"{sid}: ai.score must be int 0..100")
            if ai.get("horizon") and ai["horizon"] not in HORIZONS:
                warnings.append(f"{sid}: unusual horizon {ai['horizon']}")
            q = s.get("quadrant")
            if q and q not in QUADRANTS:
                errors.append(f"{sid}: quadrant invalid")
            elif q and isinstance(lvl, int) and isinstance(sc, int) and q != expected_quadrant(lvl, sc):
                warnings.append(f"{sid}: quadrant {q} differs from rule ({expected_quadrant(lvl, sc)})")
        else:
            warnings.append(f"{sid}: no ai block yet")
    for t in d.get("tasks") or []:
        for sid in t.get("skills") or []:
            if sid not in ids:
                errors.append(f"task {t.get('id')}: unknown skill {sid}")
    for h, moves in (d.get("roadmap") or {}).items():
        for mv in moves or []:
            for sid in mv.get("skills") or []:
                if sid not in ids:
                    errors.append(f"roadmap {h}: unknown skill {sid}")
    labels = d.get("labels") or {}
    missing = [k for k in REQUIRED_LABELS if k not in labels]
    if missing and meta.get("lang", "en")[:2] != "en":
        warnings.append(f"{len(missing)} labels missing, English fallback used: {', '.join(missing[:8])}...")
    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True)
    ap.add_argument("--template", default=str(Path(__file__).resolve().parent.parent / "template.html"))
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true", help="validate only")
    ap.add_argument("--share", action="store_true", help="strip evidence and personal details")
    args = ap.parse_args()

    data = json.loads(Path(args.data).expanduser().read_text(encoding="utf-8"))
    errors, warnings = validate(data)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 1
    if args.check:
        print("ok")
        return 0
    if not args.out:
        ap.error("--out is required unless --check")

    tpl = Path(args.template).expanduser().read_text(encoding="utf-8")
    if TOKEN not in tpl:
        print("error: data token not found in template", file=sys.stderr)
        return 1
    if args.share:
        data = make_shareable(data)
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    out = Path(args.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(tpl.replace(TOKEN, blob, 1), encoding="utf-8")
    print(f"Report written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
