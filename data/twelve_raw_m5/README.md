# Twelve Data M5 raw OHLC — base64 text parts

Each file `<SYMBOL>_<YYYY-MM>.csv.gz.b64.part-000` is the base64 text
encoding of one gzipped M5 CSV file (`<SYMBOL>_<YYYY-MM>.csv.gz`,
columns: timestamp,open,high,low,close, UTC).

Files are stored as base64 text because the GitHub connector accepts
UTF-8 text only, not binary .gz.

## Reassemble one file

```bash
base64 -d <SYMBOL>_<YYYY-MM>.csv.gz.b64.part-000 > <SYMBOL>_<YYYY-MM>.csv.gz
gunzip <SYMBOL>_<YYYY-MM>.csv.gz
```

## Reassemble all files in this folder

```bash
for p in *.csv.gz.b64.part-000; do
  base64 -d "$p" > "${p%.b64.part-000}"
done
gunzip *.csv.gz
```

`manifest.json` lists every part file with its source .gz name, gz size,
base64 size, sha256 of the .gz, and row count.
Source: Twelve Data time_series, interval 5min, keys 10-15, downloaded
2026-11-30. M15 = 3xM5, H1 = 12xM5.
