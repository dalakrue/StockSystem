# Existing memory arranged by time — all 12 cycles, Twelve OHLC net

Method: existing Twelve memory files only, data/twelve_memory/cycle*_YYYY-MM.json, arranged by time, no rebuild from raw, no repo edits, no live ledger writes. Net = sum fill.picks[].net, settled only, win = net > 0. Avg/day = delivered picks / days with at least one pick.

Total: 1,972 picks, 1,793 settled, 682 wins, 38.04%, net +5,230.1 pips (2020-2026, stored files).

Per month (all years):
- Jan cycle60k: 213 picks, 41.50%, net +627.1, 1.82/day
- Feb cycle85s: 337 picks, 40.75%, net +1,629.9, ~2.83/day, many 3/day
- Mar cycle86o: 45 picks, 48.84%, net +983.5, ~1.2/day
- Apr cycle87p: 71 picks, 44.93%, net +522.0, ~1.2/day
- May cycle88t: 0 picks
- Jun cycle89x: 0 picks
- Jul cycle78m: 427 picks, 30.05%, net -249.7, ~2.9/day
- Aug cycle67w: 89 picks, 43.82%, net +103.0, ~1.5/day
- Sep cycle91z: 351 picks, 36.52%, net +677.6, ~2.3/day
- Oct cycle92l: 244 picks, 37.60%, net +556.5, ~2.6/day
- Nov cycle93aj: 74 picks, 53.73%, net +1,185.7, ~1.05/day
- Dec cycle94t: 121 picks, 0 wins settled (most unsettled), net -97.5

Live spot-check 2021 (from /tmp/live_replay/results/, agent cancelled after May/Jul):
- Jan 2021 live: 43 delivered, 43 settled, 18 wins, 41.86%, net +118.0, 2.15/day, 5 days with 3 — stored was 39 settled, 15 wins, +47.0
- Feb 2021 live: 60 delivered, 32 wins, 53.33%, net +553.0, 3.0/day, 20 days with 3
- Mar 2021 live: 11 delivered, 6 wins, 54.55%, net +392.5, 1.22/day
- Apr 2021 live: 0 picks
- May 2021 live: 42 delivered, 20 wins, 47.62%, net +186.0, 2.0/day
- Jul 2021 live: 53 delivered, 24 wins, 45.28%, net +478.5, 2.94/day, 17 days with 3

Note: entry/day is NOT 1.82 for all months — it varies by cycle: Feb, Jul, Sep, Oct are near 3/day, Jan is 1.82/day, Mar/Apr/Nov are ~1.1-1.2/day, May/Jun are 0. The January 1.82 figure was January-only, not all cycles.
