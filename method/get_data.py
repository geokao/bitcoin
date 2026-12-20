"""Download the daily bitcoin data the tests use (price, block count, MVRV) from the free Coin Metrics community API.

Data: Coin Metrics Community Network Data, licensed CC BY-NC 4.0 (https://coinmetrics.io/community-network-data/).
It is not stored in this repository (the code here is CC0); run this script to get your own copy.

Usage:  python3 get_data.py [--end YYYY-MM-DD] [--out DIR]
  --end  keep complete UTC days through this date (inclusive). Default: the last complete day.
         The tests in this folder expect --end 2026-12-19 (they assert that day's close).
  --out  folder to write to (default: data/ beside this script). File name: coinmetrics-btc-<end>.json

Rows start at 2009-01-03 (the first block), not at the first price (2010-07-18): block height is the running total of the
daily block counts, so the rows before the first price are needed. Trailing rows with no block count (an unfinished day)
are dropped before truncating. The file is written with sorted keys, so the same data always gives the same bytes; the
script prints its sha256 (README.md gives the one for --end 2026-12-19).
"""
import sys, os, json, hashlib, datetime as dt, urllib.request

URL = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=PriceUSD,BlkCnt,CapMVRVCur"
       "&frequency=1d&page_size=10000&start_time=2009-01-03")


def fetch():
    rows, url, pages = [], URL, 0
    while url:
        req = urllib.request.Request(url, headers={"User-Agent": "btc-forecaster-get-data"})
        doc = json.loads(urllib.request.urlopen(req, timeout=120).read())
        rows += doc.get("data", []); url = doc.get("next_page_url"); pages += 1
        if pages > 20: sys.exit("ABORT: more than 20 pages")
    return rows


def main():
    a = sys.argv
    end = dt.date.fromisoformat(a[a.index("--end") + 1]) if "--end" in a else None
    out = a[a.index("--out") + 1] if "--out" in a else os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    rows = fetch()
    while rows and not rows[-1].get("BlkCnt"): rows.pop()          # unfinished day
    if end is None: end = dt.date.fromisoformat(rows[-1]["time"][:10])
    keep = [r for r in rows if dt.date.fromisoformat(r["time"][:10]) <= end]
    last = dt.date.fromisoformat(keep[-1]["time"][:10]) if keep else None
    if last != end: sys.exit(f"ABORT: the data ends {last}, before --end {end}")
    if len(keep) < 5000 or keep[0]["time"][:10] != "2009-01-03": sys.exit(f"ABORT: unexpected data ({len(keep)} rows from {keep[0]['time'][:10]})")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, f"coinmetrics-btc-{end}.json")
    with open(path, "w") as f: json.dump({"data": keep}, f, sort_keys=True)
    priced = [r for r in keep if r.get("PriceUSD")]
    print(f"wrote {path}: {len(keep)} days {keep[0]['time'][:10]} .. {end}, first price {priced[0]['time'][:10]}, "
          f"last close ${float(priced[-1]['PriceUSD']):,.2f}")
    print(f"sha256 {hashlib.sha256(open(path, 'rb').read()).hexdigest()}  {os.path.basename(path)}")


if __name__ == "__main__":
    main()
