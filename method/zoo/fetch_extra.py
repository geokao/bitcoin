"""Fetch the free extra series the zoo needs and write zoo/data/extra-<made>.json, truncated to observations <= END.
Stdlib only; parses JSON/CSV, executes nothing it downloads. Usage: python3 -I zoo/fetch_extra.py [--end 2026-12-19] [--made 2026-12-21]
Every series carries `avail_lag_days`: an integer number of days after the observation date when the value is usable, or the
string "month+2" (a monthly value for month m is usable from the 1st of month m+2: FRED M2SL release lag)."""
import json, os, sys, csv, io, time, subprocess, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "research-client/1.0"}
A = sys.argv
END = dt.date.fromisoformat(A[A.index("--end") + 1]) if "--end" in A else dt.date(2026, 12, 19)
MADE = A[A.index("--made") + 1] if "--made" in A else "2026-12-21"
CM_METRICS = ["SplyCur", "AdrActCnt", "IssTotNtv", "FeeTotNtv", "HashRate", "CapMrktCurUSD"]
CM_URL = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=" + ",".join(CM_METRICS)
          + "&frequency=1d&page_size=10000&start_time=2009-01-03")
FNG_URL = "https://api.alternative.me/fng/?limit=0&format=json"
M2_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=M2SL"
DVOL_URL = "https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=BTC&resolution=1D&start_timestamp={a}&end_timestamp={b}"


def get(url, tries=2):
    """curl with the research user agent (urllib was refused by one host on 2026-12-21)."""
    for k in range(tries):
        r = subprocess.run(["curl", "-s", "-f", "-m", "120", "-A", UA["User-Agent"], url], capture_output=True)
        if r.returncode == 0 and r.stdout: return r.stdout
        if k == tries - 1: raise RuntimeError(f"curl exit {r.returncode} for {url.split('?')[0]}")
        time.sleep(3)


def cm():
    rows = []; url = CM_URL; pages = 0
    while url:
        doc = json.loads(get(url)); rows += doc.get("data", []); pages += 1
        url = doc.get("next_page_url") or (CM_URL + "&next_page_token=" + doc["next_page_token"] if doc.get("next_page_token") else None)
    out = {m: [] for m in CM_METRICS}
    for r in rows:
        d = r["time"][:10]
        if dt.date.fromisoformat(d) > END: continue
        for m in CM_METRICS:
            v = r.get(m)
            if v not in (None, ""): out[m].append([d, float(v)])
    return out, pages, len(rows)


def fng():
    doc = json.loads(get(FNG_URL)); out = []
    for r in doc["data"]:
        d = dt.datetime.fromtimestamp(int(r["timestamp"]), dt.timezone.utc).date()
        if d <= END: out.append([d.isoformat(), float(r["value"])])
    return sorted(out)


M2_COMMITTED = os.path.join(HERE, "data", "fred-m2sl.csv")   # FRED M2SL CSV downloaded 2026-11-08, committed (public data)


def m2():
    """FRED first; FRED refused automated fetches on 2026-12-21 (HTTP 403), so fall back to the committed CSV (PROTOCOL A1 (c)).
    A reply that is not FRED's CSV (an HTML error page) counts as a refusal."""
    try:
        txt = get(M2_URL).decode(); src = M2_URL
        if not txt.split("\n", 1)[0].strip().endswith(",M2SL"): raise RuntimeError("reply is not the M2SL CSV")
    except (RuntimeError, UnicodeDecodeError) as e:
        txt = open(M2_COMMITTED).read()
        src = f"{M2_URL} (live fetch failed: {e}); used zoo/data/fred-m2sl.csv, the same FRED CSV downloaded 2026-11-08"
    rd = csv.reader(io.StringIO(txt)); head = next(rd); out = []
    for row in rd:
        if len(row) < 2 or row[1] in ("", "."): continue
        d = dt.date.fromisoformat(row[0])
        if d <= END: out.append([d.isoformat(), float(row[1])])
    return out, head, src


def dvol():
    start = dt.datetime(2021, 3, 1, tzinfo=dt.timezone.utc); stop = dt.datetime.combine(END + dt.timedelta(1), dt.time(), dt.timezone.utc)
    seen = {}; a = start; calls = 0
    while a < stop:
        b = min(a + dt.timedelta(days=900), stop)
        doc = json.loads(get(DVOL_URL.format(a=int(a.timestamp() * 1000), b=int(b.timestamp() * 1000)))); calls += 1
        for ts, o, h, l, c in doc["result"]["data"]:
            d = dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).date()
            if d <= END: seen[d.isoformat()] = float(c)
        a = b
    return sorted([k, v] for k, v in seen.items()), calls


def main():
    S = {}; notes = {}
    c, pages, nrows = cm(); notes["coinmetrics"] = f"{pages} page(s), {nrows} rows"
    for m, v in c.items():
        S[m] = dict(source=CM_URL, avail_lag_days=0, unit="Coin Metrics community metric " + m, data=v)
    S["FearGreed"] = dict(source=FNG_URL, avail_lag_days=0, unit="alternative.me Fear & Greed index 0-100 (value for the UTC date)", data=fng())
    v, head, src = m2(); S["M2SL"] = dict(source=src, avail_lag_days="month+2", unit="FRED M2SL, billions USD, monthly (obs date = 1st of month); "
                                     "usable from the 1st of the second following month", data=v, csv_header=head)
    v, calls = dvol(); notes["deribit"] = f"{calls} call(s)"
    S["DVOL"] = dict(source=DVOL_URL.format(a="<ms>", b="<ms>"), avail_lag_days=0, unit="Deribit BTC DVOL daily close (annualised %, UTC day)", data=v)
    for k, s in S.items():
        s["n"] = len(s["data"]); s["first"] = s["data"][0][0] if s["data"] else None; s["last"] = s["data"][-1][0] if s["data"] else None
    out = os.path.join(HERE, "data", f"extra-{MADE}.json")
    json.dump(dict(meta=dict(made=MADE, end=END.isoformat(), user_agent=UA["User-Agent"], notes=notes), series=S), open(out, "w"), sort_keys=True)
    for k, s in S.items(): print(f"{k:14s} n {s['n']:6d}  {s['first']} .. {s['last']}  lag {s['avail_lag_days']}")
    print("wrote", out)


if __name__ == "__main__":
    main()
