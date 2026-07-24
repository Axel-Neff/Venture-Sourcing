# Radial Signal Desk

A live monitoring dashboard for Radial Ventures' startup idea sourcing pipeline. It tracks opportunities against the 5-signal framework (pain, intent, budget, momentum, trigger), scores lateral-arbitrage candidates, and surfaces the week's trending market movers.

## What's here

```
radial-signal-desk/
├── index.html            # the dashboard (static, reads data/data.json)
├── data/
│   ├── data.json         # current week's pipeline, signals, sources, movers
│   └── history/          # timestamped snapshots, written on each update
├── scripts/
│   └── update_data.py    # merges a weekly scan patch into data.json
└── README.md
```

The dashboard is a single static page with no build step and no runtime. Everything it shows comes from `data/data.json`, so refreshing the data is the whole job.

## Viewing it

Open `index.html` directly in a browser, or serve the folder:

```bash
cd radial-signal-desk
python3 -m http.server 8080
# then open http://localhost:8080
```

## The Monday run

A Cowork scheduled task runs each Monday morning. It:

1. Scans the source hierarchy (Google Trends, Reddit, G2, YC RFS, SAM.gov, IdeaBrowser, and the rest listed on the dashboard) for the week's signals.
2. Re-scores the pipeline and identifies trending market opportunities.
3. Writes a patch and folds it into `data/data.json` via `scripts/update_data.py`, snapshotting the prior week into `data/history/`.
4. Posts a short "what changed this week" summary in chat.

To refresh manually from a scan patch:

```bash
python3 scripts/update_data.py patch.json
```

Any top-level key in the patch overrides `data.json`; `meta` and `metrics` merge key-by-key, lists are replaced.

## Pushing to GitHub

This folder is already a git repo. To publish it:

```bash
cd "radial-signal-desk"
git add -A
git commit -m "Initial Radial Signal Desk dashboard"

# create an empty repo on github.com first (no README), then:
git branch -M main
git remote add origin https://github.com/<your-org>/radial-signal-desk.git
git push -u origin main
```

To serve it free via GitHub Pages: repo Settings → Pages → deploy from `main` / root. The dashboard will be live at `https://<your-org>.github.io/radial-signal-desk/`.

## Data model

`data.json` keys: `meta`, `metrics`, `signals`, `arbitrage`, `categories`, `radar`, `movers`, `sources`. See the seeded file for the shape of each record.
