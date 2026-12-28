#!/usr/bin/env python3
"""Weekly public scorecard for the Bitcoin Price Forecaster (@BTCForecastApp).

Each run:
  1. Grades every logged row whose 1-month, 3-month, 6-month or 1-year target date
     now has a complete Coin Metrics daily close (UTC).
  2. With --add, logs a new weekly row from the live price, using the live
     Forecaster's own code (docs/forecaster.js and docs/params.json) through
     scorecard/compute_forecast.js.
  3. Rewrites scorecard/SCORECARD.md from scorecard/scorecard.csv.

A logged forecast is never edited. Before writing, the script checks that every
forecast column of every existing row is exactly what it was, and that a grading
cell, once filled, is never changed. It never touches method/forecast-log.csv.

Usage (from the repository root; needs Node.js 18+ and Python 3.9+):
  python3 scorecard/update_scorecard.py            # grade due rows, refresh SCORECARD.md
  python3 scorecard/update_scorecard.py --add      # also log this week's forecast
  python3 scorecard/update_scorecard.py --set-x-post 1 https://x.com/BTCForecastApp/status/...
  python3 scorecard/update_scorecard.py --fill-commit
Fixed snapshot (used for the Week 1 baseline):
  --spot 48501.53 --spot-source Coinbase --tip 982050 --time 19:20 --date 2026-12-28
"""
import argparse
import csv
import datetime as dt
import json
import os
import subprocess
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CSV_PATH = os.path.join(HERE, "scorecard.csv")
MD_PATH = os.path.join(HERE, "SCORECARD.md")

HORIZONS = [("1m", 30, "1 month"), ("3m", 90, "3 months"), ("6m", 180, "6 months"), ("1y", 365, "1 year")]

COLUMNS = [
    "week", "snapshot_date", "snapshot_time_utc", "spot_usd", "spot_source",
    "last_close_date", "last_close_usd", "params_schema", "params_data_end", "engine_sha256",
]
for key, _, _ in HORIZONS:
    COLUMNS += ["method_" + key, "target_" + key, "mid_" + key, "low_" + key, "high_" + key,
                "label_" + key, "growth_" + key + "_pct"]
COLUMNS += ["commit_sha", "commit_time_utc", "x_post_url"]
for key, _, _ in HORIZONS:
    COLUMNS += ["actual_" + key, "in_80_" + key]
COLUMNS += ["graded_on", "note"]

GRADING = ["actual_" + k for k, _, _ in HORIZONS] + ["in_80_" + k for k, _, _ in HORIZONS]
# Forecast columns are frozen once a row is written.
FROZEN = [c for c in COLUMNS if c not in (["commit_sha", "commit_time_utc", "x_post_url", "graded_on", "note"] + GRADING)]
# Cells that may be filled once, while empty, and never changed afterwards.
FILL_ONCE = ["commit_sha", "commit_time_utc", "x_post_url"] + GRADING

CM_URL = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics"
          "?assets=btc&metrics=PriceUSD,BlkCnt&frequency=1d&page_size=10000")
COINBASE = "https://api.coinbase.com/v2/prices/BTC-USD/spot"
KRAKEN = "https://api.kraken.com/0/public/Ticker?pair=XBTUSD"
TIP = "https://mempool.space/api/blocks/tip/height"


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "btc-forecast-scorecard"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8")


def fetch_history(path):
    """Full Coin Metrics daily history, from 2009. The block-clock models need the early rows."""
    data = json.loads(get(CM_URL))
    if data.get("next_page_url"):
        raise SystemExit("Coin Metrics returned more than one page; extend the fetch before logging.")
    if not data["data"] or data["data"][0]["time"][:4] != "2009":
        raise SystemExit("Coin Metrics history does not start in 2009; refusing to compute.")
    with open(path, "w") as f:
        json.dump(data, f)
    return data["data"]


def closes_by_date(rows):
    out = {}
    for r in rows:
        if r.get("PriceUSD") not in (None, ""):
            out[r["time"][:10]] = float(r["PriceUSD"])
    return out


def live_spot():
    try:
        v = float(json.loads(get(COINBASE, 20))["data"]["amount"])
        if v > 0:
            return v, "Coinbase"
    except Exception:
        pass
    v = float(json.loads(get(KRAKEN, 20))["result"]["XXBTZUSD"]["c"][0])
    if not v > 0:
        raise SystemExit("No live price from Coinbase or Kraken.")
    return v, "Kraken"


def block_tip():
    try:
        return int(get(TIP, 20).strip())
    except Exception:
        return None


def read_rows():
    if not os.path.exists(CSV_PATH):
        return []
    with open(CSV_PATH, newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise SystemExit("scorecard.csv columns differ from the expected list; not writing.")
        return list(reader)


def write_rows(rows):
    with open(CSV_PATH, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLUMNS})


def pct1(x):
    """Signed percent with one decimal, rounded half away from zero, like the page's growth figures."""
    v = float(x) * 100
    r = int(abs(v) * 10 + 0.5) / 10
    if r == 0:
        return "0.0"
    return ("-" if v < 0 else "+") + "{:.1f}".format(r)


def money(v):
    return "${:,.0f}".format(float(v))


def long_date(iso):
    d = dt.date.fromisoformat(iso)
    return "{} {}, {}".format(d.strftime("%B"), d.day, d.year)


def compute(spot, tip, history_path, date):
    cmd = ["node", os.path.join(HERE, "compute_forecast.js"), repr(float(spot)),
           "" if tip is None else str(tip), history_path, date]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit("compute_forecast.js failed:\n" + res.stderr)
    return json.loads(res.stdout)


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ""


def check_frozen(before, after):
    old = {r["week"]: r for r in before}
    new = {r["week"]: r for r in after}
    for week, r in old.items():
        if week not in new:
            raise SystemExit("Refusing to write: week {} would be removed.".format(week))
        for c in FROZEN:
            if r.get(c, "") != new[week].get(c, ""):
                raise SystemExit("Refusing to write: week {} column {} would change.".format(week, c))
        for c in FILL_ONCE:
            if r.get(c, "") and r.get(c, "") != new[week].get(c, ""):
                raise SystemExit("Refusing to write: week {} column {} is already filled.".format(week, c))


def grade(rows, closes, today):
    changed = []
    for r in rows:
        for key, _, _ in HORIZONS:
            target = r["target_" + key]
            if r.get("actual_" + key):
                continue
            # A daily close is complete only after that UTC day has ended.
            if target >= today or target not in closes:
                continue
            actual = closes[target]
            lo, hi = float(r["low_" + key]), float(r["high_" + key])
            r["actual_" + key] = "{:.2f}".format(actual)
            r["in_80_" + key] = "1" if lo <= actual <= hi else "0"
            r["graded_on"] = today
            changed.append((r["week"], key, target, actual))
    return changed


def fill_commits(rows):
    """Record the commit that first added each row, once that commit exists."""
    history = git("log", "--reverse", "--format=%H", "--", "scorecard/scorecard.csv")
    if not history:
        return
    for r in rows:
        if r.get("commit_sha"):
            continue
        prefix = r["week"] + "," + r["snapshot_date"] + ","
        for sha in history.splitlines():
            blob = git("show", sha + ":scorecard/scorecard.csv")
            if any(line.startswith(prefix) for line in blob.splitlines()):
                r["commit_sha"] = sha
                when = git("show", "-s", "--format=%cI", sha)
                if when:
                    t = dt.datetime.fromisoformat(when).astimezone(dt.timezone.utc)
                    r["commit_time_utc"] = t.strftime("%Y-%m-%d %H:%M")
                break


def scores(rows):
    out = {}
    for key, _, _ in HORIZONS:
        checked = [r for r in rows if r.get("actual_" + key)]
        inside = below = above = 0
        for r in checked:
            a = float(r["actual_" + key])
            if r["in_80_" + key] == "1":
                inside += 1
            elif a < float(r["low_" + key]):
                below += 1
            else:
                above += 1
        pending = sorted(r["target_" + key] for r in rows if not r.get("actual_" + key))
        out[key] = dict(checked=len(checked), inside=inside, below=below, above=above,
                        next_check=pending[0] if pending else "")
    return out


def growth_text(r, key):
    g = r.get("growth_" + key + "_pct", "")
    if g == "":
        return ""
    label = "CAGR " if key == "1y" else ""
    shown = "0%" if g in ("0.0", "+0.0", "-0.0") else g.replace("-", "\u2212") + "%"
    return label + shown


def write_md(rows):
    rows = sorted(rows, key=lambda r: int(r["week"]))
    latest = rows[-1]
    sc = scores(rows)
    L = []
    L.append("# Bitcoin Price Forecaster weekly scorecard")
    L.append("")
    L.append("The free [Bitcoin Price Forecaster](https://geokao.github.io/bitcoin/) makes a forecast every week "
             "for 3 months, 6 months, and 1 year ahead, shared on X at [@BTCForecastApp](https://x.com/BTCForecastApp). "
             "This log keeps each weekly forecast exactly as it was published, including the 1-month forecast, "
             "and checks it later against the price that actually arrived.")
    L.append("")
    L.append("The forecasts are computed with the live page's own code, [`docs/forecaster.js`](../docs/forecaster.js) "
             "and [`docs/params.json`](../docs/params.json), from the live Bitcoin price. "
             "This log is separate from [`method/forecast-log.csv`](../method/forecast-log.csv).")
    L.append("")
    L.append("## Latest forecast: week {}, {}".format(latest["week"], long_date(latest["snapshot_date"])))
    L.append("")
    L.append("Bitcoin price when the forecast was made: **{}** ({} spot, {} UTC).".format(
        money(round(float(latest["spot_usd"]))), latest["spot_source"], latest["snapshot_time_utc"]))
    L.append("")
    L.append("| Ahead | Target date (UTC) | Forecast | Range | Range label | Growth from today's price |")
    L.append("| --- | --- | --- | --- | --- | --- |")
    for key, _, name in HORIZONS:
        if key == "1m":
            continue
        L.append("| {} | {} | {} | {} to {} | {} | {} |".format(
            name, long_date(latest["target_" + key]), money(latest["mid_" + key]),
            money(latest["low_" + key]), money(latest["high_" + key]), latest["label_" + key],
            growth_text(latest, key)))
    L.append("")
    L.append("Growth follows the live page: at 1 year it is the yearly growth rate (CAGR); at 3 and 6 months it is the "
             "plain change from today's price. The 1-month forecast is kept in [scorecard.csv](scorecard.csv) so the "
             "1-month track record can be graded too.")
    L.append("")
    L.append("## Track record so far")
    L.append("")
    L.append("| Ahead | Forecasts checked | Inside the range | Below the range | Above the range | Next check (UTC) |")
    L.append("| --- | --- | --- | --- | --- | --- |")
    for key, _, name in HORIZONS:
        s = sc[key]
        nxt = long_date(s["next_check"]) if s["next_check"] else "none pending"
        if s["checked"] == 0:
            L.append("| {} | 0 | none yet | none yet | none yet | {} |".format(name, nxt))
        else:
            L.append("| {} | {} | {} of {} | {} | {} | {} |".format(
                name, s["checked"], s["inside"], s["checked"], s["below"], s["above"], nxt))
    L.append("")
    L.append("## Every weekly forecast")
    L.append("")
    L.append("| Week | Date (UTC) | Bitcoin | 3 months: forecast (range) | 6 months: forecast (range) | "
             "1 year: forecast (range) | X post | Commit |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        cells = []
        for key in ("3m", "6m", "1y"):
            cells.append("{} ({} to {})".format(money(r["mid_" + key]), money(r["low_" + key]), money(r["high_" + key])))
        post = "[post]({})".format(r["x_post_url"]) if r.get("x_post_url") else "not posted yet"
        if r.get("commit_sha"):
            commit = "[`{}`](https://github.com/geokao/bitcoin/commit/{})".format(r["commit_sha"][:7], r["commit_sha"])
        else:
            commit = "see history"
        L.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["week"], r["snapshot_date"], money(round(float(r["spot_usd"]))), cells[0], cells[1], cells[2],
            post, commit))
    L.append("")
    L.append("### Checks")
    L.append("")
    L.append("| Week | 1 month: actual | Inside | 3 months: actual | Inside | 6 months: actual | Inside | "
             "1 year: actual | Inside |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        cells = []
        for key, _, _ in HORIZONS:
            if r.get("actual_" + key):
                a = float(r["actual_" + key])
                if r["in_80_" + key] == "1":
                    res = "yes"
                elif a < float(r["low_" + key]):
                    res = "no, below"
                else:
                    res = "no, above"
                cells += [money(a), res]
            else:
                cells += ["due " + r["target_" + key], ""]
        L.append("| {} | {} |".format(r["week"], " | ".join(cells)))
    L.append("")
    L.append("The 1-month forecast and range for every week are in [scorecard.csv](scorecard.csv).")
    L.append("")
    L.append("## How a forecast is checked")
    L.append("")
    L.append("- Each weekly row is checked at four target dates: 30, 90, 180, and 365 days after its snapshot date.")
    L.append("- The actual price is the Coin Metrics daily close (PriceUSD, UTC) on the target date, the same source the Forecaster uses.")
    L.append("- A forecast is inside when the logged low is less than or equal to the actual price, and the actual price is less than or equal to the logged high.")
    L.append("- The score for each length is the number of checked forecasts whose actual price landed inside the range.")
    L.append("- Misses are reported too, as below the range or above it.")
    L.append("- \"Inside\" means inside the range logged that week. The page calls the 3-month and 1-year ranges \"80% range\". "
             "It calls the 6-month range \"Likely range\", because that range held in 86% of its past tests. The label columns record the page's wording.")
    L.append("- Weekly forecasts overlap, especially at 6 months and 1 year, so the number checked counts forecasts, not separate stretches of market history.")
    L.append("- A logged forecast is never edited. If the method changes later, earlier rows keep the numbers and method they were logged with.")
    L.append("")
    L.append("## How to verify")
    L.append("")
    L.append("1. Open the [commit history of scorecard.csv](https://github.com/geokao/bitcoin/commits/main/scorecard/scorecard.csv). "
             "Each row first appears in one commit, and that commit's hash and time are its permanent timestamp.")
    L.append("2. Compare later versions of the file with that first commit. The forecast columns of an earlier row never change.")
    L.append("3. Recompute a week with [`update_scorecard.py`](update_scorecard.py) and the live page code, using the price, time, and settings recorded in that row.")
    L.append("4. Check each actual price against the Coin Metrics daily close on the target date.")
    L.append("")
    L.append("## Disclaimer")
    L.append("")
    L.append("This is a learning tool and a public record of its forecasts, not financial advice.")
    L.append("")
    with open(MD_PATH, "w") as f:
        f.write("\n".join(L))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--add", action="store_true", help="log a new weekly forecast")
    ap.add_argument("--spot", type=float)
    ap.add_argument("--spot-source", default=None)
    ap.add_argument("--tip", type=int)
    ap.add_argument("--time", help="UTC time of the price, HH:MM")
    ap.add_argument("--date", help="UTC snapshot date, YYYY-MM-DD")
    ap.add_argument("--note", default="")
    ap.add_argument("--set-x-post", nargs=2, metavar=("WEEK", "URL"))
    ap.add_argument("--fill-commit", action="store_true", help="record the commit that first added each row")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    now = dt.datetime.now(dt.timezone.utc)
    today_utc = now.strftime("%Y-%m-%d")
    snapshot_date = a.date or today_utc
    before = read_rows()
    rows = [dict(r) for r in before]

    hist_path = os.path.join(HERE, ".coinmetrics.json")
    history = fetch_history(hist_path)
    closes = {d: v for d, v in closes_by_date(history).items() if d < today_utc}

    graded = grade(rows, closes, today_utc)

    if a.add:
        if any(r["snapshot_date"] == snapshot_date for r in rows):
            raise SystemExit("A row for {} is already logged; not adding another.".format(snapshot_date))
        if a.spot:
            spot, src = a.spot, (a.spot_source or "Coinbase")
        else:
            spot, src = live_spot()
        tip = a.tip if a.tip is not None else block_tip()
        res = compute(spot, tip, hist_path, snapshot_date)
        week = str(max([int(r["week"]) for r in rows] + [0]) + 1)
        row = {c: "" for c in COLUMNS}
        row.update({
            "week": week,
            "snapshot_date": snapshot_date,
            "snapshot_time_utc": a.time or now.strftime("%H:%M"),
            "spot_usd": "{:.2f}".format(spot),
            "spot_source": src,
            "last_close_date": res["last_close_date"],
            "last_close_usd": "{:.2f}".format(res["last_close_usd"]),
            "params_schema": str(res["params_schema"]),
            "params_data_end": res["params_data_end"],
            "engine_sha256": res["engine_sha256"],
            "note": a.note,
        })
        for key, _, _ in HORIZONS:
            h = res["horizons"][key]
            row["method_" + key] = h["method"]
            row["target_" + key] = h["target"]
            row["mid_" + key] = str(h["mid"])
            row["low_" + key] = str(h["low"])
            row["high_" + key] = str(h["high"])
            row["label_" + key] = h["label"]
            row["growth_" + key + "_pct"] = pct1(h["growth_mid"])
        rows.append(row)
        print("Logged week {} for {}: spot {:.2f} ({})".format(week, snapshot_date, spot, src))
        for key, _, name in HORIZONS:
            h = res["horizons"][key]
            print("  {}: {} ({} to {}), {}, {} {}%, target {}, method {}".format(
                name, h["mid"], h["low"], h["high"], h["label"], h["growth_kind"], pct1(h["growth_mid"]),
                h["target"], h["method"]))

    if a.set_x_post:
        week, url = a.set_x_post
        hit = [r for r in rows if r["week"] == week]
        if not hit:
            raise SystemExit("No week {}.".format(week))
        if hit[0].get("x_post_url"):
            raise SystemExit("Week {} already has an X post URL.".format(week))
        hit[0]["x_post_url"] = url

    if a.fill_commit:
        fill_commits(rows)

    check_frozen(before, rows)
    for week, key, target, actual in graded:
        print("Graded week {} {} on {}: actual {:.2f}".format(week, key, target, actual))
    if not graded:
        print("No new checks were due.")
    if a.dry_run:
        print("Dry run: nothing written.")
        if os.path.exists(hist_path):
            os.remove(hist_path)
        return
    if not rows:
        raise SystemExit("No rows logged yet. Run with --add to log the first week.")
    write_rows(rows)
    write_md(rows)
    if os.path.exists(hist_path):
        os.remove(hist_path)
    print("Wrote scorecard/scorecard.csv and scorecard/SCORECARD.md")


if __name__ == "__main__":
    main()
