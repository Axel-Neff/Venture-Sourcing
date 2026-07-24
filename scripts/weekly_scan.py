#!/usr/bin/env python3
"""Unattended weekly market-signal scan for the Radial Signal Desk.

Runs on GitHub Actions (or any server). Calls the Anthropic API with the
web_search tool to scan the source hierarchy, produce a JSON patch for
data/data.json, and write a dated markdown brief into reports/.

Env:
    ANTHROPIC_API_KEY   required
    ANTHROPIC_MODEL     optional, defaults to claude-sonnet-5

The model is asked to return one JSON object:
    { "patch": { ...data.json keys... }, "summary_md": "..." }

We merge `patch` via update_data.py's logic and commit the brief.
"""
import json, os, sys, re
from datetime import date, timedelta
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "data.json"
REPORTS = ROOT / "reports"
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5")

sys.path.insert(0, str(ROOT / "scripts"))
from update_data import merge, load  # reuse merge semantics

SYSTEM = """You are the weekly market-signal scanner for Radial Ventures' startup idea sourcing pipeline, following the product-idea-sourcing methodology: the 5-signal framework (pain, intent, budget, momentum, trigger), lateral arbitrage, and ruthless kill criteria.

You will be given last week's dashboard data. Run web searches for signals from the past 7 days across: YC RFS updates, Google Trends movers, Reddit/G2 complaint patterns, funding rounds and M&A in the tracked categories, new government solicitations (SAM.gov, Challenge.gov, Federal Register), and IdeaBrowser. Find NEW opportunities not already tracked, and material movement on existing ones.

Then produce an updated dashboard dataset. Rules:
- composite score = round(avg(pain, budget, timing) * 20); verdict "go" if >= 87 else "validate"
- keep the signals list to the 8 strongest; preserve schema exactly
- radar values are 0-1 aggregates across all tracked ideas per axis
- movers: 3-5 items with a one-line evidence note including real figures
- set meta.week to the current ISO week label (e.g. "W31 2026"), meta.next_run to next Monday, and write a 1-2 sentence meta.summary of what changed

Return ONLY a single JSON object, no prose around it:
{"patch": {<any data.json top-level keys to change>}, "summary_md": "<a short scannable markdown brief: what's new, what moved and why, new GO verdicts, anything killed. Include source links.>"}"""


def extract_json(text):
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(json)?", "", text).rsplit("```", 1)[0]
    start = text.find("{")
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return json.loads(text[start:i + 1])
    raise ValueError("no JSON object found in model output")


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY not set", file=sys.stderr)
        sys.exit(1)

    current = load(DATA)
    client = anthropic.Anthropic()

    next_monday = date.today() + timedelta(days=(7 - date.today().weekday()) % 7 or 7)
    user = (
        f"Today is {date.today().isoformat()}. Next Monday is {next_monday.isoformat()}.\n\n"
        f"Last week's dashboard data:\n```json\n{json.dumps(current, indent=2)}\n```\n\n"
        "Run the weekly scan and return the JSON object."
    )

    resp = client.messages.create(
        model=MODEL,
        max_tokens=8000,
        system=SYSTEM,
        tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 12}],
        messages=[{"role": "user", "content": user}],
    )

    text = "".join(b.text for b in resp.content if getattr(b, "type", None) == "text")
    result = extract_json(text)

    merged = merge(current, result["patch"])
    merged.setdefault("meta", {})["generated"] = date.today().isoformat()
    DATA.write_text(json.dumps(merged, indent=2) + "\n")

    REPORTS.mkdir(exist_ok=True)
    week = merged.get("meta", {}).get("week", date.today().isoformat())
    brief = f"# Signal Desk — {week}\n\n_{date.today().isoformat()}_\n\n{result['summary_md']}\n"
    (REPORTS / f"{date.today().isoformat()}.md").write_text(brief)
    (REPORTS / "latest.md").write_text(brief)

    print(f"Scan complete: {week}. Data and brief updated.")


if __name__ == "__main__":
    main()
