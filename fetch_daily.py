"""Daily bars from Yahoo's chart endpoint into a plain CSV (no key)."""
import csv, json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timezone


def fetch(symbol, span="2y", interval="1d"):
    q = urllib.parse.urlencode({"interval": interval, "range": span})
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}?{q}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    res = payload["chart"]["result"][0]
    quote = res["indicators"]["quote"][0]
    rows = []
    for i, ts in enumerate(res["timestamp"]):
        o, h, l, c, v = (quote[k][i] for k in ("open", "high", "low", "close", "volume"))
        if None in (o, h, l, c):
            continue
        rows.append((datetime.fromtimestamp(ts, timezone.utc).date().isoformat(), o, h, l, c, v or 0))
    return res["meta"], rows


def main():
    symbol = sys.argv[1] if len(sys.argv) > 1 else "NQ=F"
    span = sys.argv[2] if len(sys.argv) > 2 else "2y"
    out = sys.argv[3] if len(sys.argv) > 3 else "data/daily.csv"
    meta, rows = fetch(symbol, span)
    folder = os.path.dirname(out)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "open", "high", "low", "close", "volume"])
        w.writerows(rows)
    print(f"{out}: {len(rows)} bars, {meta.get('symbol')} {meta.get('dataGranularity')}")


if __name__ == "__main__":
    main()
