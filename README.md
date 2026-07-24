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
│   ├── update_data.py    # merges a weekly scan patch into data.json
│   └── weekly_scan.py    # unattended scan: Anthropic API + web search
├── reports/              # dated weekly briefs (latest.md is the newest)
├── requirements.txt
├── .github/workflows/
│   └── weekly-scan.yml   # Monday 07:00 ET GitHub Actions cron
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

## The Monday run (unattended, on GitHub Actions)

`.github/workflows/weekly-scan.yml` runs every Monday at 07:00 America/New_York on GitHub's servers — no machine of yours needs to be on. Each run:

1. Calls the Anthropic API (`scripts/weekly_scan.py`) with the web_search tool to scan the source hierarchy (Google Trends, Reddit, G2, YC RFS, SAM.gov, IdeaBrowser, and the rest listed on the dashboard) for the past week's signals.
2. Re-scores the pipeline and identifies trending market opportunities.
3. Merges the results into `data/data.json`.
4. Writes a dated brief into `reports/` (and `reports/latest.md`).
5. Commits both back to the repo, so the live dashboard and the briefs update themselves.

### One-time setup

1. Add a repository secret: Settings → Secrets and variables → Actions → New repository secret, name `ANTHROPIC_API_KEY`, value your Anthropic key.
2. Give Actions write access: Settings → Actions → General → Workflow permissions → "Read and write permissions".
3. That's it. Trigger a test run any time from the Actions tab → "Weekly Signal Scan" → "Run workflow".

Note on timing: GitHub cron is UTC. `0 11 * * 1` is 07:00 EDT (summer). It shifts to 06:00 during EST — change the cron to `0 12 * * 1` if you want a fixed 07:00 year-round.

### Manual refresh from a patch

If you ever want to hand-edit the data from a scan patch:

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

### Password gate

The dashboard opens with a password prompt (currently `RadialVentures`). The page stores a SHA-256 hash of the password and unlocks only on a match, remembering it for the browser session.

**This is light obscurity, not real security.** GitHub Pages is static hosting with no server, so the gate runs entirely in the browser. Anyone who views the page source or requests `data/data.json` directly can bypass it. Use it to keep casual visitors out, not to protect sensitive data.

To change the password, hash the new value and replace `PW_HASH` in `index.html`:

```bash
printf 'YourNewPassword' | shasum -a 256 | awk '{print $1}'
```

For genuine access control, host on a platform with real auth instead: a private repo behind Cloudflare Access, Netlify password protection, or Vercel with authentication.

## Data model

`data.json` keys: `meta`, `metrics`, `signals`, `arbitrage`, `categories`, `radar`, `movers`, `sources`. See the seeded file for the shape of each record.
