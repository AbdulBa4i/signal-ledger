# Signal Ledger

A local market research workstation for checking daily price data, exploring indicators and replaying research against the data available on a given date.

I'm [Abdul Bari Siddiqua](https://github.com/AbdulBa4i), a final-year Information Science Engineering student interested in machine learning and business analytics. My work on [BizGuard AI](https://github.com/AbdulBa4i/bizguard-ai-public) focuses on explaining predictions. In this project I'm interested in an earlier question. What data went into the analysis, and was it usable?

I adapted an existing workstation and added a standalone Python check for daily market data. I also updated the dashboard and replaced machine-specific setup paths with project-relative defaults.

## Check a CSV in under a minute

Run this from the repository root with Python 3.12 or later. The checker uses the standard library and works offline.

```sh
python3 scripts/check_bars.py data/fixtures/sample-bars.csv
```

The synthetic sample has three rows and zero issues. To try a failure case, copy the file, change the first close from 103 to 110 and run the command on your copy. The checker flags line 2 because the reported high is 104.

Use one instrument per file and the header `date,open,high,low,close,volume`. The checker reports duplicate or out-of-order dates, malformed rows, non-finite values, prices outside the daily range and negative volume. It leaves the file unchanged. Exit codes are 0 for clean rows, 1 for row issues and 2 for file or header errors. It doesn't check exchange calendars or verify prices against a provider.

## Run the workstation

The full application uses PostgreSQL for metadata, Parquet for daily observations and DuckDB for queries. The existing package, command names and environment variables use `market_cortex` or `MARKET_CORTEX` for compatibility.

From the repository root on macOS or Linux, start the API.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python scripts/market_cortex.py serve
```

In a second terminal, use Node.js 22 and npm.

```sh
cd apps/workstation
npm ci
npm run dev
```

Open [the dashboard](http://127.0.0.1:3000) and check [API health](http://127.0.0.1:8765/api/v1/health). Without a database the API reports `not_configured`. To load data, use a dedicated PostgreSQL database, set `MARKET_CORTEX_DATABASE_URL` locally and follow the [migration and bootstrap guide](docs/operations/LOCAL_RUNBOOK.md). Keep credentials and private exports out of Git.

## Verification

```sh
python3 -m unittest discover -s tests -p test_check_bars.py
npm --prefix apps/workstation run typecheck
npm --prefix apps/workstation test
```

The [analytics notes](docs/analytics/PHASE_2_ANALYTICS.md) explain how the indicators are calculated. Historical validation reports describe earlier pilot environments. Machine-specific deployment records are excluded from this edition.

[More projects](https://github.com/AbdulBa4i?tab=repositories) · [LinkedIn](https://www.linkedin.com/in/abdul-bari-164569400/)
