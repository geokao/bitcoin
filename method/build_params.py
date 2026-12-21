"""Build docs/params.json for the live page from the outputs of the two tests (test_nearterm.py: 1 day to 3 months;
test_horizons.py: 6 months to 10 years). Needs core.py and test_planc_trend.py (numpy) for the trend gaps (rule 7).

Reads, from DATA:  params-nearterm.json · nearterm/results.json · params-horizons.json · horizons/results.json
                   coinmetrics-btc-<data end>.json (the data both tests ran on)
  DATA = data/ beside this script if it holds params-nearterm.json, else ../data.
Writes docs/params.json (docs/ beside this script if it exists, else ../docs), or the file given with --out.
  --tables         print the result tables (markdown) that method/README.md carries
  --readme FILE    replace the block between <!-- tables:start --> and <!-- tables:end --> in FILE with those tables

Rules (fixed before any number was read; the page only displays what this file decides):
  1. Only the 8 lengths of time the page shows: 1, 7, 30, 90, 180, 365, 1826, 3652 days.
  2. Range label: "80% range" only where the measured share of past tests the range held is 75-85%; anywhere else
     "Likely range", with the measured share printed beside it. Where no share could be measured (5 and 10 years:
     no test date has 30 earlier finished tests at that length), the page says so and never prints "80%".
  3. Scorecard. 1 day to 3 months: on the weekly tests since 2016-07-10 (the ones the method was picked on), the range
     score the pick used (mean interval score), the share of tests the range held and the typical miss, for the method
     shown, the other three candidates and Cycle Repeat. 6 months to 10 years: per test period with >= 52 test dates, the
     typical miss (the measure the pick used) of this length's method, the runner-up on the picking period (5 and 10
     years only), Cycle Repeat (where it is defined) and "price stays put". Periods in date order.
  4. "Ran high" note where the method's forecast was above the real price in more than 70% of the tests it was chosen on.
  5. "Few separate stretches" note where those tests span fewer than 3 non-overlapping stretches of that length.
  6. Recent record. 1 day to 3 months: every daily test date from 2026-10-01 whose outcome is known, for the method shown.
     6 months and 1 year: the last 12 finished weekly tests on the picking period, each against the range built only from
     the errors finished before it (the walk-forward coverage rule); how many held, missed below / above, and ran high.
  7. Trend gap: for a method built on a trend (calendar or block clock), its gap to that trend (log10 price minus the trend
     fitted on data up to that day) at every test date of the period it was picked on; the lowest and highest are stored
     so the page can say when today's gap lies outside every tested one. Also the gap on the data's last day (twin check).
  8. "Price stays put" not beaten: where the method's middle is today's price because no challenger passed rule 1.
  9. Excluded but better: a method left out by the "defined on every test date" rule that scored better than the winner on
     the test dates where it is defined (report only; it decides nothing).
 10. Case box (added 2026-12-20, after the results): at 1 year, the typical miss of the method shown against the three
     published models tested the same way on its picking period (the calendar-time power law C-LINE, the block-time power
     law B-LINE, Cycle Repeat). Asserted: same tests for all four, and the method shown beats each one (else the build stops,
     since the box would then be false). The count of successful challenges is kept by hand in CHALLENGES below.
"""
import sys, os, re, json, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data") if os.path.exists(os.path.join(HERE, "data", "params-nearterm.json")) else os.path.join(HERE, "..", "data")
DOCS = os.path.join(HERE, "docs") if os.path.isdir(os.path.join(HERE, "docs")) else os.path.join(HERE, "..", "docs")
sys.path[:0] = [HERE, os.path.dirname(HERE)]          # core.py / test_planc_trend.py: beside this file (public) or one level up
import core, test_planc_trend as PT

SHOW = [1, 7, 30, 90, 180, 365, 1826, 3652]
NEAR = [1, 7, 30, 90]
LONG = [180, 365, 1826, 3652]
NEAR_ID = {"N0": "RW_VOL", "N3": "RW_PLAIN", "N4": "ENS_VOL", "N6": "PULL_VOL"}
NEAR_POINT = {"RW_VOL": "NAIVE", "RW_PLAIN": "NAIVE", "ENS_VOL": "C_ENS", "PULL_VOL": "C_PULL"}
NEAR_WINDOWS = [("W16", "2016-07-10"), ("W19", "2019-01-06"), ("W22", "2022-01-02")]
LONG_ORDER = ["W13", "W16", "W19", "W22"]          # date order of the test periods' starts
LIVE_KEY = "LIVE (daily origins from 2026-10-01)"
LIVE_FROM = "2026-10-01"
MIN_ORIGINS = 52
HIGH_NOTE, FEW_STRETCHES = 0.70, 3
LONG_RECENT = 12
RUNNER_UP = (1826, 3652)
CASE_H, CASE_RIVALS = 365, ("C-LINE", "B-LINE", "CYCLE REPEAT")     # rule 10: the three published models, in the box's order
CASE_LITERAL = {"2026-12-19": (493, "B-ENS", (1.36, 1.59, 1.51, 1.80))}  # the figures quoted when the box was written
CHALLENGES = {"successful": 0, "as_of": "2026-12-20"}                 # hand-kept: update per the README's Refresh section
TREND = {"PULL_VOL": "calendar", "ENS_VOL": "calendar", "C_LINE": "calendar", "C_PULL": "calendar", "C_ENS": "calendar", "C_K75": "calendar",
         "B_LINE": "block", "B_PULL": "block", "B_ENS": "block"}      # NAIVE / RW_VOL / RW_PLAIN / CYCLE_REPEAT use no trend


def pid(name): return name.replace("-", "_").replace(" ", "_")     # "B-ENS" -> "B_ENS", "CYCLE REPEAT" -> "CYCLE_REPEAT"


def label_for(cov):
    if cov is None: return "Likely range", "unmeasured"
    return ("80% range" if 0.75 <= cov <= 0.85 else "Likely range"), "measured"


def load():
    j = lambda p: json.load(open(os.path.join(DATA, p)))
    return j("params-nearterm.json"), j("nearterm/results.json"), j("params-horizons.json"), j("horizons/results.json")


def near_high(rows, start, n_expected):
    """(share of weekly test dates, from start on a 7-day grid, where the point forecast was above the outcome, those dates);
    rows = [date, L, U, point, actual]"""
    s0 = dt.date.fromisoformat(start); seen = {}
    for d, L, U, p, y in rows:
        dd = dt.date.fromisoformat(d)
        if dd >= s0 and (dd - s0).days % 7 == 0 and d not in seen: seen[d] = p > y
    assert len(seen) == n_expected, (start, len(seen), n_expected)
    return sum(seen.values()) / len(seen), sorted(seen)


class Gaps:
    """rule 7: gap to the trend at a date, with the trend fitted on data up to that date only (the tests' own fits)"""
    def __init__(self, path):
        self.D = core.Data(path); self.A = PT.Arr(self.D)

    def at(self, kind, d):
        t = self.D.idx(dt.date.fromisoformat(d)); assert 0 <= t < len(self.D.days) and str(self.D.days[t]) == d, d
        if kind == "calendar":
            a, n = self.D.fit(t); return core.resid(self.D, a, n, t)
        p = PT.fit(self.A, "T2", t); return float(self.A.y[t] - (p["a"] + p["b"] * self.A.H[t]))

    def tested(self, kind, dates):
        g = [(self.at(kind, d), d) for d in dates]; lo, hi = min(g), max(g)
        return {"min": lo[0], "min_date": lo[1], "max": hi[0], "max_date": hi[1], "n": len(g)}


def wf_band(es, ds, i, h):
    """the range at test i from the errors finished before it (test_horizons.wf_cover's rule: >= 30 of them)"""
    past = sorted(e for (_, e), d in zip(es, ds) if (ds[i] - d).days >= h)
    if len(past) < 30: return None
    return past[int(0.10 * (len(past) - 1))], past[int(0.90 * (len(past) - 1))]


def long_recent(es, h, cov):
    """rule 6, 6 months and 1 year; es = [(date, error = forecast - actual, log10)] on the picking period"""
    ds = [dt.date.fromisoformat(d) for d, _ in es]; hit = tot = 0
    for i, (_, e) in enumerate(es):                              # control: the whole list must reproduce the test's coverage
        b = wf_band(es, ds, i, h)
        if b: tot += 1; hit += b[0] <= e <= b[1]
    assert (hit, tot) == (cov["hit"], cov["checks"]), (h, hit, tot, cov)
    out = {"kind": "last", "n": LONG_RECENT, "first": es[-LONG_RECENT][0], "last": es[-1][0], "held": 0, "below": 0, "above": 0, "high": 0}
    for i in range(len(es) - LONG_RECENT, len(es)):
        e = es[i][1]; lo, hi = wf_band(es, ds, i, h)
        out["held"] += lo <= e <= hi; out["below"] += e > hi; out["above"] += e < lo; out["high"] += e > 0
    return out


def build(PN, RN, PH, RH):
    G = Gaps(os.path.join(DATA, f"coinmetrics-btc-{PN['data_end']}.json"))
    assert str(G.D.days[-1]) == PN["data_end"] and abs(G.D.P[-1] - PN["price_end"]) < 1e-6, "the data file is not the one the tests ran on"
    out = {"schema": 4, "data_end": PN["data_end"], "show": [str(h) for h in SHOW],
           "nearterm": {"ewma_lambda": PN["lambda"], "seed_returns": 30, "pool_start": PN["pool_start"], "horizons": {}},
           "long": {"horizons": {}}}
    assert PN["data_end"] == RN["data_end"] == RH["meta"]["data_through"] == PH["meta"]["data_through"], "the two tests ran on different data"
    assert PN["shipped"] == RN["addendum_posthoc"]["final_shipped"], "params-nearterm and results disagree on the shipped models"
    A2 = RN["addendum2_1d_posthoc"]
    for h in NEAR:
        k = str(h); code = PN["shipped"][k]; model = NEAR_ID[code]; zq = PN["z_quantiles"][k]
        assert zq["model"] == code, (h, zq["model"], code)
        tab = (lambda w: A2["tables"][w]) if h == 1 else (lambda w: RN["tables"][w][k])
        r2 = A2["rule2"] if h == 1 else RN["rule2"][k]
        assert r2["model"] == code and (A2["shipped"] if h == 1 else RN["shipped"][k]) == code, (h, "rule-1 model differs from the final model")
        cov = r2["coverage"]; lab, kind = label_for(cov)
        T = tab("W16"); order = [code] + [c for c in ("N0", "N3", "N6", "N4") if c != code] + ["N1"]
        sc = {"kind": "near", "from": NEAR_WINDOWS[0][1], "tests": T[code]["n"],
              "rows": [{"id": NEAR_ID.get(c, "CYCLE_REPEAT"), "score": T[c]["mean_score"], "held": T[c]["coverage"], "miss": T[c]["point_median_miss"]} for c in order]}
        assert all(T[c]["n"] == T[code]["n"] for c in order), (h, "candidates scored on different test dates")
        orows = A2["origins"][code] if h == 1 else RN["origins"][k][code]
        high, gdates = near_high(orows, NEAR_WINDOWS[0][1], T[code]["n"])
        sp = (A2["rule4_splits"] if h == 1 else RN["rule4_splits"][k])[LIVE_KEY]; lv = tab("LIVE")[code]
        assert sp["n"] == lv["n"] and (sp["n"] == 0 or abs(sp["coverage"] - lv["coverage"]) < 1e-12), (h, sp, lv)
        recent = None if sp["n"] == 0 else {"kind": "since", "from": LIVE_FROM, "n": sp["n"], "held": sp["coverage"], "below": sp["missed_below"], "above": sp["missed_above"]}
        r1 = A2["rule1"] if h == 1 else RN["rule1"][k]; tk = TREND.get(model)
        out["nearterm"]["horizons"][k] = {
            "model": model, "q_kind": "return" if model == "RW_PLAIN" else "z", "q": [zq["q10"], zq["q50"], zq["q90"]], "q_n": zq["n"],
            "range_label": lab, "coverage_kind": kind, "coverage": cov, "coverage_n": T[code]["n"],
            "chosen_on": NEAR_WINDOWS[0][1], "high": high, "ran_high": high > HIGH_NOTE, "scorecard": sc, "recent": recent,
            "naive_unbeaten": NEAR_POINT[model] == "NAIVE" and not any(v["qualifies"] for v in r1.values()),
            "trend": tk, "gap_tested": G.tested(tk, gdates) if tk else None, "gap_at_data_end": G.at(tk, PN["data_end"]) if tk else None}
    for h in LONG:
        k = str(h); R = RH["horizons"][k]; P = PH["horizons"][k]; win = R["winner"]; pw = R["primary"]
        assert P["winner"] == win and P["primary_window"] == pw, (h, "params-horizons and results disagree")
        b = R["band"]; c = R["coverage"]; W = R["windows"][pw]
        cov = c["share"] if c["checks"] else None; lab, kind = label_for(cov)
        per = [w for w in LONG_ORDER if R["windows"][w]["reported"] and R["windows"][w]["n"] >= MIN_ORIGINS]
        runner = min((m for m in R["eligible"] if m != win), key=lambda m: W["cand"][m]["med_abs"]) if h in RUNNER_UP else None
        ids = [win] + ([runner] if runner else []) + [m for m in ("CYCLE REPEAT", "NAIVE") if m not in (win, runner)]
        rows = [{"id": pid(m), "role": "this" if m == win else "runner_up" if m == runner else None,
                 "miss": [R["windows"][w]["cand"].get(m, {}).get("miss") for w in per]} for m in ids]
        sc = {"kind": "long", "periods": [{"window": w, "from": R["windows"][w]["first"], "tests": R["windows"][w]["n"]} for w in per],
              "rows": [r for r in rows if any(v is not None for v in r["miss"])]}
        high = W["cand"][win]["high"]; st = W["nonoverlap"]
        assert abs(high - P["scorecard"][pw]["winner"]["high"]) < 1e-12 and st == P["scorecard"][pw]["nonoverlap"]
        es = [(d, e) for d, e in R["errors"][win] if d >= W["first"]]
        assert len(es) == W["n"], (h, len(es), W["n"])
        recent = long_recent(es, h, c) if c["checks"] else None
        better = []
        for m, xr in R["report_only_excluded"].items():
            if xr["miss"] < xr["winner_miss"]:
                d0 = re.search(r"on (\d{4}-\d\d-\d\d)\)", R["excluded"][m]).group(1)
                better.append({"id": pid(m), "miss": xr["miss"], "winner_miss": xr["winner_miss"], "n": xr["n"], "of": W["n"], "missing_from": d0})
        tk = TREND.get(pid(win))
        out["long"]["horizons"][k] = {
            "model": pid(win), "band_log10": [-b["q90"], -b["q10"]], "range_label": lab, "coverage_kind": kind, "coverage": cov,
            "coverage_n": c["checks"], "chosen_on": W["first"], "chosen_origins": W["n"], "high": high, "ran_high": high > HIGH_NOTE,
            "stretches": st, "few_stretches": st < FEW_STRETCHES, "scorecard": sc, "recent": recent, "excluded_better": better,
            "trend": tk, "gap_tested": G.tested(tk, [d for d, _ in es]) if tk else None, "gap_at_data_end": G.at(tk, PN["data_end"]) if tk else None}
    out["case"] = case_box(RH); out["challenges"] = dict(CHALLENGES)
    return out


def case_box(RH):
    """rule 10: the 1-year typical miss of the method shown vs the three published models, on the picking period's tests"""
    R = RH["horizons"][str(CASE_H)]; W = R["windows"][R["primary"]]; win = R["winner"]; cand = W["cand"]
    assert all(cand[m]["n"] == W["n"] for m in (win,) + CASE_RIVALS), "case box: not the same tests for all four"
    assert all(cand[win]["miss"] < cand[m]["miss"] for m in CASE_RIVALS), "case box: the method shown does not beat all three"
    lit = CASE_LITERAL.get(RH["meta"]["data_through"])
    if lit:
        got = (W["n"], win, tuple(round(cand[m]["miss"], 2) for m in (win,) + CASE_RIVALS))
        assert got == lit, f"case box: {got} differs from the figures quoted {lit}"
    return {"h": CASE_H, "from": W["first"], "tests": W["n"], "this": {"id": pid(win), "miss": cand[win]["miss"]},
            "rivals": [{"id": pid(m), "miss": cand[m]["miss"]} for m in CASE_RIVALS]}


# ---------------------------------------------------------------- tables for method/README.md
NNAME = {"N0": "RW-VOL: price stays put, range sized to recent jumpiness (EWMA)", "N3": "RW-PLAIN: price stays put, range from all past same-length moves",
         "N4": "ENS-VOL: trend pull + cycle echo, jumpiness-sized range", "N6": "PULL-VOL: trend pull, jumpiness-sized range",
         "N1": "CYCLE REPEAT: replay of the last 210,000 blocks", "N2": "FIXED BAND: trend pull + cycle echo, fixed range from an earlier full-history backtest",
         "N2-WF": "WALK-FORWARD BAND (post-hoc): trend pull + cycle echo, range from its own earlier misses",
         "N0-P16": "RW-VOL with moves pooled from 2016 (post-hoc, never picks)"}
LNAME = {180: "6 months", 365: "1 year", 730: "2 years", 1095: "3 years", 1826: "5 years", 2557: "7 years", 3652: "10 years"}
DNAME = {1: "1 day", 7: "1 week", 30: "1 month", 90: "3 months"}


def x(v): return "—" if v is None else f"×{v:.3f}"
def pc(v): return "—" if v is None else f"{v:.1%}"
def usd(v): return f"${v:,.0f}"
def gp(v): return f"{v:+.3f} (×{10 ** v:.2f})"


def tables(PN, RN, PH, RH, P):
    L = []; a = L.append
    A2 = RN["addendum2_1d_posthoc"]
    a(f"Generated by `build_params.py --tables` from `data/nearterm/results.json` and `data/horizons/results.json` (data through {PN['data_end']}, last close {usd(PN['price_end'])}).")
    a("")
    a("### 1 day to 3 months: what the page uses")
    a("")
    a("| length | method | range held (weekly tests since 2016-07-10) | label | recent record (daily tests since 2026-10-01) | from the last close |")
    a("|---|---|---|---|---|---|")
    for h in NEAR:
        e = P["nearterm"]["horizons"][str(h)]; r = PN["ranges_end"][str(h)]; rc = e["recent"]
        rec = "— (none finished yet)" if rc is None else f"{pc(rc['held'])} of {rc['n']} (missed below {rc['below']}, above {rc['above']})"
        a(f"| {DNAME[h]} | {e['model']} | {pc(e['coverage'])} of {e['coverage_n']} | {e['range_label']} | {rec} | {usd(r['point'])} ({usd(r['low'])} – {usd(r['high'])}) on {r['date']} |")
    a("")
    AP = RN["addendum_posthoc"]["tables"]["W16"]
    for h in NEAR:
        T = dict(A2["tables"]["W16"] if h == 1 else RN["tables"]["W16"][str(h)]); T.update(AP[str(h)])
        ship = PN["shipped"][str(h)]
        a(f"**{DNAME[h]}: every model, weekly tests since 2016-07-10** (interval score: lower is better; it charges for width and 10× for a miss)")
        a("")
        a("| model | tests | interval score | range held | typical range width | typical miss of the middle |")
        a("|---|---|---|---|---|---|")
        for m in ["N0", "N3", "N4", "N6", "N1", "N2", "N2-WF", "N0-P16"]:
            s = T[m]; tag = " **(used)**" if m == ship else ""
            a(f"| {NNAME[m]}{tag} | {s['n']} | {s['mean_score']:.4f} | {pc(s['coverage'])} | {x(s['median_width'])} | {x(s['point_median_miss'])} |")
        a("")
        a("Post-hoc rows were added after the first results (labelled so in the test output); they could not change the pick unless they passed")
        a("their own stricter rule, and none did." if h == 1 else "their own stricter rule, and none did.")
        a("")
    a("### 6 months to 10 years: every length tested (the page shows 6 months, 1 year, 5 years, 10 years)")
    a("")
    a("| length | chosen on (tests) | winner | typical miss | Cycle Repeat | price stays put | range held | forecast above outcome | separate stretches | from the last close |")
    a("|---|---|---|---|---|---|---|---|---|---|")
    for k, R in RH["horizons"].items():
        h = int(k); pw = R["primary"]; W = R["windows"][pw]; C = W["cand"]; w = R["winner"]; c = R["coverage"]; T = RH["today"][k]
        held = f"{pc(c['share'])} of {c['checks']}" if c["checks"] else "not measurable yet"
        a(f"| {LNAME[h]}{'' if h in SHOW else ' (not shown)'} | since {W['first']} ({W['n']}) | {w} | {x(C[w]['miss'])} | {x(C.get('CYCLE REPEAT', {}).get('miss'))} | {x(C['NAIVE']['miss'])} | {held} | {C[w]['high']:.0%} | {W['nonoverlap']} | {usd(T['point'])} ({usd(T['lo'])} – {usd(T['hi'])}) on {T['date']} |")
    a("")
    for k, R in RH["horizons"].items():
        h = int(k)
        if h not in SHOW: continue
        pw = R["primary"]; W = R["windows"][pw]
        a(f"**{LNAME[h]}: every eligible method, weekly tests since {W['first']}** (typical miss = 10^median |log10 error|; lower is better)")
        a("")
        a("| method | tests | typical miss | forecast above outcome |")
        a("|---|---|---|---|")
        for m in sorted(R["eligible"], key=lambda m: W["cand"][m]["med_abs"]):
            s = W["cand"][m]; a(f"| {m}{' **(winner)**' if m == R['winner'] else ''} | {s['n']} | {x(s['miss'])} | {s['high']:.0%} |")
        if R["excluded"]: a(f"\nNot eligible here: {', '.join(R['excluded'])} (undefined on some test dates: too little history before them, or longer than the four-year replay).")
        for e in P["long"]["horizons"][k]["excluded_better"]:
            a(f"\nReport only, decides nothing: {e['id'].replace('_', '-')} scored {x(e['miss'])} against the winner's {x(e['winner_miss'])} on the {e['n']} of {e['of']} "
              f"test dates where it is defined; the rule fixed before the tests left it out because it is undefined on {e['missing_from']} (fewer than 365 past pairs).")
        a("")
    a("### Today's gap to the trend vs the tested gaps")
    a("")
    a("Gap = log10 price minus the trend fitted on data up to that day (block clock for the B- methods, calendar for PULL-VOL), at every")
    a("test date of the period the method was picked on. The page warns when today's gap lies outside the tested ones.")
    a("")
    a(f"| length | method | trend | gap on {PN['data_end']} | lowest tested (date) | highest tested (date) | test dates |")
    a("|---|---|---|---|---|---|---|")
    for h in SHOW:
        e = P["nearterm"]["horizons"].get(str(h)) or P["long"]["horizons"][str(h)]
        if not e["trend"]: continue
        g = e["gap_tested"]
        a(f"| {DNAME.get(h) or LNAME[h]} | {e['model']} | {e['trend']} | {gp(e['gap_at_data_end'])} | {gp(g['min'])} ({g['min_date']}) | {gp(g['max'])} ({g['max_date']}) | {g['n']} |")
    a("")
    a("### Recent record, 6 months and 1 year")
    a("")
    a("The last 12 finished weekly tests on the picking period, each against the range built only from the errors finished before it.")
    a("")
    a("| length | tests started | range held | missed below | missed above | forecast above the outcome |")
    a("|---|---|---|---|---|---|")
    for h in LONG:
        r = P["long"]["horizons"][str(h)]["recent"]
        if r: a(f"| {LNAME[h]} | {r['first']} to {r['last']} | {r['held']} of {r['n']} | {r['below']} | {r['above']} | {r['high']} of {r['n']} |")
    a("")
    return L


def main():
    a = sys.argv
    PN, RN, PH, RH = load()
    P = build(PN, RN, PH, RH)
    if "--tables" in a or "--readme" in a:
        T = tables(PN, RN, PH, RH, P)
        if "--readme" in a:
            f = a[a.index("--readme") + 1]; s = open(f, encoding="utf-8").read()
            i, j = s.index("<!-- tables:start -->"), s.index("<!-- tables:end -->")
            open(f, "w", encoding="utf-8").write(s[:i] + "<!-- tables:start -->\n" + "\n".join(T) + "\n" + s[j:])
            print("rewrote the tables in", f)
        else: print("\n".join(T))
        return
    path = a[a.index("--out") + 1] if "--out" in a else os.path.join(DOCS, "params.json")
    open(path, "w").write(json.dumps(P, indent=1) + "\n")
    print("wrote", os.path.normpath(path))
    L = P["long"]["horizons"]; g = L["365"]; cb = P["case"]
    print(f"VERIFIED: case box (1 year, {cb['tests']} weekly tests since {cb['from']}): {cb['this']['id']} ×{cb['this']['miss']:.4f} vs "
          + ", ".join(f"{r['id']} ×{r['miss']:.4f}" for r in cb["rivals"]) + f"; challenges {P['challenges']}")
    print(f"VERIFIED: block-clock gap on the {P['data_end']} close {g['gap_at_data_end']:+.4f} log10 (price = ×{10 ** g['gap_at_data_end']:.3f} the trend); "
          f"lowest gap at a 1-year test date since {g['chosen_on']}: {g['gap_tested']['min']:+.4f} on {g['gap_tested']['min_date']} ({g['gap_tested']['n']} dates)")
    for h in SHOW:
        e = (P["nearterm"]["horizons"].get(str(h)) or P["long"]["horizons"][str(h)])
        print(f"  {h:>4} d  {e['model']:9s} {e['range_label']:13s} coverage {pc(e['coverage'])} ({e['coverage_n']})  high {e['high']:.1%}{' RAN HIGH' if e['ran_high'] else ''}"
              + (f"  stretches {e['stretches']}{' FEW' if e['few_stretches'] else ''}" if "stretches" in e else "")
              + ((f"  recent {pc(e['recent']['held'])} of {e['recent']['n']}" if e["recent"]["kind"] == "since" else f"  recent {e['recent']['held']} of {e['recent']['n']} (high {e['recent']['high']})")
                 + f" (below {e['recent']['below']}, above {e['recent']['above']})" if e.get("recent") else "")
              + (f"  gap today {e['gap_at_data_end']:+.4f} vs tested {e['gap_tested']['min']:+.4f}..{e['gap_tested']['max']:+.4f} -> {'OUTSIDE' if not e['gap_tested']['min'] <= e['gap_at_data_end'] <= e['gap_tested']['max'] else 'inside'}" if e["trend"] else "")
              + ("  naive unbeaten" if e.get("naive_unbeaten") else "") + "".join(f"  better-but-excluded {b['id']} {b['miss']:.3f} vs {b['winner_miss']:.3f} ({b['n']}/{b['of']})" for b in e.get("excluded_better", [])))


if __name__ == "__main__":
    main()
