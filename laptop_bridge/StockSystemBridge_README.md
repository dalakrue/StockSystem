# StockSystemBridge.mq5 — MT5 LIVE inside MT5 (no .bat, no terminal)

Runs **inside** MetaTrader 5 as an Expert Advisor. Attach it once to any
chart and it publishes the MT5 LIVE snapshot + heartbeat itself, every
30 seconds, while MT5 is open. No `.bat` file, no black window, no
separate bridge program.

## What it publishes (same JSON the dashboard already reads)

- `data/mt5_live.json` — account, balance, equity, open positions
  (symbol, BUY/SELL, volume, entry, current, **SL, TP exactly as MT5
  holds them**, open time, gross pips), closed deals (paired IN/OUT
  by position id, exit reason TP / SL / MANUAL / OTHER)
- `data/mt5_bridge_heartbeat.json` — terminal_open, broker, server,
  account, symbols open in Market Watch, updated time

Example — the trade on the screenshot, USDCAD SELL 0.01, entry
1.42528, SL 1.43033, TP 1.41833, is reported exactly like that:
SL/TP come from the position, never invented.

## Setup (once, ~2 minutes)

1. Copy `StockSystemBridge.mq5` to
   `C:\Program Files\Doo Prime MT5\MQL5\Experts\`
2. Open MetaEditor, open the file, press **F7** to compile — no errors.
3. In MT5: **Tools > Options > Expert Advisors** — tick
   **"Allow WebRequest for listed URL"** and add
   `https://api.github.com`
4. Make a GitHub token (classic, `repo` scope) — the EA needs it to
   write the two files to the repo, which is how the dashboard
   (Streamlit Cloud, no laptop access) sees them. Without a token
   the EA only writes local files under `MQL5\Files\StockSystem\`
   and the dashboard still shows NOT DETECTED.
5. Drag **StockSystemBridge** onto any chart (e.g. EURUSD), tick
   **"Allow Algo Trading"**, paste the token into `InpGithubToken`,
   click OK.
6. Leave MT5 open. The dashboard shows **MT5 OPEN** within a
   minute. Remove the EA from the chart to stop it.

## Inputs

| Input | Default | Meaning |
|---|---|---|
| `InpIntervalSeconds` | 30 | Publish every N seconds |
| `InpGithubToken` | (empty) | GitHub token, repo scope; empty = local files only |
| `InpGithubRepo` | `dalakrue/StockSystem` | Repo the files are written to |
| `InpUploadToGithub` | true | Upload snapshot + heartbeat to GitHub |
| `InpMaxClosedDeals` | 200 | Closed deals kept in the snapshot |

## If the dashboard still says NOT DETECTED

- Check the Experts / Journal tab in MT5: the EA prints
  `StockSystemBridge: published N open, M closed — GitHub
  snapshot HTTP 200/201, heartbeat HTTP 200/201` every 30 s.
  HTTP 401 = wrong token. HTTP 404 = wrong repo name.
  A WebRequest error = the `https://api.github.com` URL is not
  allowed in Tools > Options > Expert Advisors.
- The EA only runs while MT5 is open and Algo Trading is allowed
  (the smiley / algo icon on the chart). Closing MT5 stops it.
- The dashboard restores the snapshot/heartbeat from the repo
  every 5 minutes at most, and shows a snapshot as fresh for
  15 minutes — a first publish can take up to a minute to appear.
