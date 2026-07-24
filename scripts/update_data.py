#!/usr/bin/env python3
"""Merge a weekly scan into data/data.json.

The Monday scheduled run does the research (via Claude's web tools) and calls
this script with a JSON patch to fold the new findings into the dashboard data.
This keeps the dashboard a pure static site: no runtime, no API keys.

Usage:
    python scripts/update_data.py path/to/patch.json

The patch may contain any top-level keys from data.json. Lists are replaced,
the `meta` and `metrics` objects are merged key-by-key. A timestamped copy of
the previous data is written to data/history/ so week-over-week is preserved.
"""
import json, sys, shutil
from datetime import datetime, date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "data.json"
HIST = ROOT / "data" / "history"


def load(p):
    return json.loads(p.read_text()) if p.exists() else {}


def merge(base, patch):
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            base[k].update(v)
        else:
            base[k] = v
    return base


def main():
    if len(sys.argv) < 2:
        print("usage: update_data.py <patch.json>")
        sys.exit(1)
    patch = load(Path(sys.argv[1]))
    current = load(DATA)

    HIST.mkdir(parents=True, exist_ok=True)
    if current:
        stamp = current.get("meta", {}).get("generated", date.today().isoformat())
        shutil.copy(DATA, HIST / f"data-{stamp}.json")

    merged = merge(current, patch)
    merged.setdefault("meta", {})["generated"] = date.today().isoformat()
    DATA.write_text(json.dumps(merged, indent=2) + "\n")
    print(f"Updated {DATA} at {datetime.now():%Y-%m-%d %H:%M}")


if __name__ == "__main__":
    main()
