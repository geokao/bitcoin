"""Build docs/params.json for the live page from the outputs of the two tests (test_nearterm.py: 1 day to 3 months;
test_horizons.py: 6 months to 10 years). Needs core.py and test_planc_trend.py (numpy) for the trend gaps (rule 7).

Reads, from DATA:  params-nearterm.json · nearterm/results.json · params-horizons.json · horizons/results.json
                   coinmetrics-btc-<data end>.json (the data both tests ran on); near_update.json beside this script (rule 15)
  DATA = data/ beside this script if it holds params-nearterm.json, else ../data.
Writes docs/params.json (docs/ beside this script if it exists, else ../docs), or the file given with --out.
  --tables         print the result tables (markdown) that method/README.md carries
  --readme FILE    replace the block between <!-- tables:start --> and <!-- tables:end --> in FILE with those tables

Rules (fixed before any number was read; the page only displays what this file decides):
  1. Only the 8 tested lengths of time the page shows: 1, 7, 30, 90, 180, 365, 1826, 3652 days (plus the untested 20-year row, rule 11).
  2. Range label: "80% range" only where the measured share of past tests the range held is 75-85%; any other measured
     share "Likely range", printed beside it. Where no share could be measured (5 and 10 years: no test date has 30
     earlier finished tests at that length), "Range" and never "80%"; the rebuild notes say why.
     20 years (rule 11): "Range" (2026-12-21, at the owner's request; untested, said in the rebuild notes).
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
 10. Case box (added 2026-12-20, after the results; rivals moved to rule 13 on 2026-12-21): the 1-year typical miss of the
     method shown on its picking period (tests, start). The rival counts come from rule 13 (the model zoo), which scored the
     same 1-year tests: asserted equal (n and score). The count of successful challenges is kept by hand in CHALLENGES below.
 11. 20 years (added 2026-12-21): a ninth length, 7,305 days, from data/y20/results.json (written by y20.py under
     PREREG-20y-2026-12-21.md, whose sha256 the results must carry). Nothing is chosen here: point = B-LINE at 7,305 days,
     range = the frozen band_log10 multipliers, page text = that spec's section 6 sentences copied from the spec file with
     the {...} slots filled mechanically (years from matched_middle.hs and origin dates, stretches rounded to a whole number,
     N = round(100 * matched_middle.high)); {matched middle} and {k} stay as slots: the page fills them from its live trend
     line with the frozen multipliers stored here (at the data end they equal results.json). Trend gap (rule 7) over the
     weekly origins behind the range. See realized_bears() for rule 12 (the realized-price table, report only).
 13. Rival models (added 2026-12-21, from the finished zoo scoring; nothing is chosen here): zoo/results.json (written by
     zoo/run.py + zoo/page_counts.py under zoo/PROTOCOL.md), copied as found. Per length: scored, counted (models and distinct
     ideas), the three bins, the rivals that scored lower (named with a plain gloss from ZOO_GLOSS; a lower rival without one
     stops the build), whether the length is decided (>= 8 effective blocks), the reality-check p and the parts of ours.
     Also: the MVRV / realized-price entries' bins grouped as in ZOO_MVRV (a group whose members' bins differ stops the build),
     R2's descriptive record and its 1-year forecast from the data end, and the 20-year listing grouped as in ZOO_2046 (every
     row with a value in exactly one group). Asserted: same data file (sha), same shipped method per length, same 1-year tests
     and score as rule 10, B-LINE's 2046 value = the 20-year point of rule 11. For the rebuild notes (2026-12-21, part 3): every
     scored row's bin per length (counted or not), the rows that scored lower but do not count (with why), the counted rows
     whose interval has zero width, and at 1 year the too-close-to-call rows with why each does not count.
 14. The bar's strictness (added 2026-12-21, after the scoring; report only): gate_audit.json, written by gate_audit.py from the
     zoo's own per-date losses, must carry the sha256 of the zoo/results.json read here and reproduce its reality-check p at
     every decided length (both asserted). Copied as found: the lead a rival on every test date needs for p < 0.05, the
     shipped score, the reality check over each lower rival alone, the studentized version, the rule-C rivals with no data
     before 2019, and the planted ids scored together.
 15. Update of 2026-12-21 (post hoc: chosen after the first results, on the same history): at 1 and 3 months the method shown is
     RW_TERM, from near_update.json (written by near_update.py; its results_sha and data sha must match the files read here).
     These two lengths are the one exception to "the method shown is the one zoo/results.json was scored against" (rule 13):
     checked, results.json must still carry the FIRST method there, and near_update.json must say it replaced that method and
     meets the thresholds. The rival bins, counts and lower rows at 1 and 3 months are then those against RW_TERM; the first
     run's bins and reality-check p are kept under "first". The score, share held and q's are recomputed here and must equal
     near_update.json. Also from this date, for every length with measured coverage: how often the price ended below and above
     the range and how many separate stretches the tests cover ("tails"); at 1 year the winner's lead over the calendar
     version of the same method with its 90% interval ("selection"); at 20 years how many of the 10-year forecasts match
     today on none of the three measures.
 16. Outside checks of 2026-12-21 (report only, scored after the first run; they choose nothing): "chance" from
     random_price_test.json (simulated prices with no pull back to the trend line), "curves" from growth_curves.json (two curves
     that level off and one published address formula), "grid" from near_grid-30.json / near_grid-90.json. Asserted: their
     figures for the page's own methods equal this build's, and the count printed on the 1-year card is a whole number.
 18. Tighter ranges (added 2026-12-21 at the owner's request, AFTER the first results, on the same history; the middles do not change).
     a. 80% range at the lengths in RANGE_4Y (6 months, 1 year). Errors here = actual - forecast (log10) at the weekly test dates. Two pools:
        test dates in the last 1,461 days, and test dates since 2016-07-10 (the first range's pool). Upper end = the 90th percentile of the
        four-year pool; lower end = the LOWER of the two 10th percentiles. Range = middle + [lower, upper]. A past test uses only errors
        finished by its date and needs 52 or more in each pool. Held share, tests, score: range_robust.json "final", recomputed here from
        horizons/results.json and asserted equal. The twelve versions scored first: range_test.json. The label follows rule 2. The first
        range stays in the entry as "first_range"; a length taken out of RANGE_4Y goes back to it.
     b. 50% range: the 25th and 75th percentiles of the same past errors (at the lengths in RANGE_4Y: the four-year pool). It is stored, and
        shown, only where it held in 45% to 55% of the weekly tests (HALF_HELD); every tested share is kept under "ranges".
 19. The page's short sentences (added 2026-12-21 at the owner's request; wording only, nothing is chosen here): "front". Counts: at each
     tested length, the outside models and indicators scored and how many of them this page's method scored better than, close calls
     included. Outside = every scored entry of the zoo except LEFT_OUT (since 2026-12-22, at the owner's request): R1 and R2, this project's own
     rules, and B_LINE, this page's own method at 5, 10 and 20 years. The build stops if LEFT_OUT is not exactly the rules (family R) plus
     the methods in use that the zoo lists. "left_out" keeps how those entries did at each length, because leaving them out moves the shares;
     "first" = the same outside counts in the first run at the two updated lengths. The "zoo" block still mirrors the published run, all entries in. "updown": the share of all start days since 2016-07-10 on which the close was
     higher / lower 1, 30 and 90 days later. "since": the close on the recent record's first day and the last stored close. "rp_ways": the
     entries of ZOO_MVRV plus this project's own rules from the realized price (R1, R2), and which of them scored clearly lower where.
     The build stops when a sentence stops being true: up to 1 year no outside model did clearly better (a lower score with its whole 90% interval
     below zero: "matching or beating", the subtitle since 2026-12-23; "dvol_long", from dvol_blend_test.json, names the lengths where DVOL did on its full set of
     dates, which start before 2022, and "all_days" what a test on every day gives, from dvol_weekday_check.json); at 1 year no rival scored lower ("a clean sweep"), and none of those rerun from every start day did either
     ("sweep_days", from sweep_weekday_check.json, which also names the ones that scored lower on a single weekday); every length scores better than at least 3 out of 4;
     at 1 and 3 months the same number scored worse, and the same number clearly; each share of days is between 40% and 60% ("too close to call"); at 1 day, 1
     month and 3 months the middle is today's price; the pull shrinks the gap ("gap_left"; below zero = past gaps have on average ended on the other side of the curve, and the card says
     that) and the four-year replay is scaled down; at most one of
     the realized-price entries scored clearly lower, at one length. "known": the typical miss of three well-known models (KNOWN_IDS, the same three
     at every length; none whose rebuild failed its check) next to the page's method at 6 months to 10 years, kept only where the model was scored on exactly the same test dates; the build
     stops if one of them misses by less than the page's method.
 20. The three numbers that open the page's case box (added 2026-12-22 at the owner's request; a count, nothing is chosen here): "front.proof".
     "prices" = the days with a PriceUSD in the stored data file, first to last (the build stops if a day in between has none, or if the
     last one is not the data end). "models" = the distinct outside entries (rule 19: without LEFT_OUT) of zoo/results.json that were scored at
     one length or more; "scored" has the number per length. "forecasts" = the sum, over each of them at every length, of its test dates: each is
     one forecast compared with the real price at its target date; "left_out" has the same sum for the entries left out. The dates are the same at 1 month and 3 months, where near_update.json scores the
     same entries against the new method (the build stops if they differ). Left out of all three: the daily block counts, MVRV and the zoo's extra
     series (not prices), registered entries that could not run, LEFT_OUT, and every version this project tried of its own methods.
 17. Forecast log: --log FILE appends this data end's nine forecasts (last stored close, whole dollars; at the first data end also
     the ranges replaced on 2026-12-21) to an append-only CSV and writes nothing else. FILE's sidecar (.check.json) holds its row count
     and sha256: an edited, removed or hand-added line stops the run, and so does a row that differs from this build's.
"""
import sys, os, re, io, csv, json, math, hashlib, datetime as dt
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data") if os.path.exists(os.path.join(HERE, "data", "params-nearterm.json")) else os.path.join(HERE, "..", "data")
DOCS = os.path.join(HERE, "docs") if os.path.isdir(os.path.join(HERE, "docs")) else os.path.join(HERE, "..", "docs")
sys.path[:0] = [HERE, os.path.dirname(HERE)]          # core.py / test_planc_trend.py: beside this file (public) or one level up
import core, test_planc_trend as PT
import near_update as NU                              # rule 15 (needs numpy and scipy, through zoo/)

SHOW = [1, 7, 30, 90, 180, 365, 1826, 3652]           # the tested lengths; the page also shows Y20 (rule 11)
Y20 = 7305
Y20_LENGTHS = [365, 730, 1095, 1461, 1826, 2557, 3652]   # PREREG-20y section 4 (= y20.py HZG): the past lengths the matched sets draw on
PREREG20 = next(p for p in (os.path.join(HERE, "PREREG-20y-2026-12-21.md"), os.path.join(HERE, "..", "PREREG-20y-2026-12-21.md")) if os.path.exists(p))
RP_GAP, RP_BEAR, RP_AFTER, RP_NOTE = 365, 30, (90, 180, 365), 180   # rule 12 (realized_bears)
RANGE_4Y = (180, 365)                                  # rule 18: the lengths whose 80% range uses the last four years of errors
RANGE_WINDOW, RANGE_MIN, HALF_HELD = 1461, 52, (0.45, 0.55)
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
CASE_H = 365                                                           # rule 10
CASE_LITERAL = {"2026-12-19": (493, "B-ENS", 1.36)}                   # the figures quoted when the box was written
CHALLENGES = {"successful": 0, "as_of": "2026-12-21"}                 # hand-kept: update per the README's Refresh section
ZOO = next((p for p in (os.path.join(HERE, "zoo"), os.path.join(HERE, "..", "zoo")) if os.path.exists(os.path.join(p, "results.json"))), None)
# rule 13: every rival the page can name, in plain words: (name, note); the page prints  name (ID, note)
ZOO_GLOSS = {"DVOL": ("the options market’s volatility gauge", "its implied volatility: the price swing traders expect"),
             "EUTHYMIA": ("a published trend-and-cycle model", ""),
             "LPPL_PERRENOD_M1A": ("a published boom-and-bust cycle curve", "")}
UPDOWN = (1, 30, 90)                                                   # rule 19
RP_OWN = ("R1", "R2")                                                 # rule 19: this project's own rules from the realized price
LEFT_OUT = (*RP_OWN, "B_LINE")                                         # rules 19 and 20: scored in the zoo, but not outside models: left out of every count on the page
ZOO_MVRV = [("mvrv", "MVRV used to correct this page’s forecast (plain, and as the MVRV Z-score)", ("MVRV", "MVRV_Z")),
            ("bands", "MVRV’s extreme bands", ("MVRV_EXTREME_BANDS",)),
            ("lines", "The realized price and the lines built from it (delta, top and investor price), each as a line the price is pulled toward",
             ("REALIZED_PRICE", "DELTA_CAP", "TOP_CAP", "INVESTOR_PRICE"))]
# the 20-year listing's groups: (key, label for one, label for several, kins, ids placed here by name); ours (B_LINE) is shown apart
ZOO_2046 = [("trend", "a long-run growth curve", "long-run growth curves", {"PL_CAL", "PL_QUANT", "PL_BLOCK", "PL_DECAY", "PL_SHIFT"}, ()),
            ("boom", "a boom-and-bust cycle curve", "boom-and-bust cycle curves", {"LPPL"}, ()),
            ("scurve", "an S-curve (growth that levels off)", "S-curves (growth that levels off)", {"SIGMOID"}, ()),
            ("rainbow", "the original 2014 rainbow chart", "rainbow charts", set(), ("RAINBOW_2014",)),
            ("network", "a network-size model (Metcalfe’s law on active addresses)", "network-size models", {"NETWORK"}, ()),
            ("s2f", "a stock-to-flow model", "stock-to-flow models", {"S2F"}, ())]
NEAR_UPDATE = os.path.join(HERE, "near_update.json")                  # rule 15
CHANCE, CURVES = os.path.join(HERE, "random_price_test.json"), os.path.join(HERE, "growth_curves.json")   # rule 16
RANGE_TEST, RANGE_ROBUST = os.path.join(HERE, "range_test.json"), os.path.join(HERE, "range_robust.json")   # rule 18
EMA100 = os.path.join(HERE, "ema100_test.json")                    # README section only
LOG_COLS = ["made_from", "added", "length_days", "target_date", "method", "middle_usd", "low_usd", "high_usd", "note"]          # rule 17
ZOO_URL = "https://github.com/geokao/bitcoin/blob/main/method/zoo/"
GATE = os.path.join(HERE, "gate_audit.json")                          # rule 14 (gate_audit.py beside this file)
DATA_SHA = {"2026-12-19": "56c4341b3c6adbd82cc6f512fa24ef920a81fb7a84961dce24e99c1d2d3ff609"}   # sha256 of get_data.py --end <date> (page's rebuild notes); add one per refresh
TREND = {"PULL_VOL": "calendar", "ENS_VOL": "calendar", "C_LINE": "calendar", "C_PULL": "calendar", "C_ENS": "calendar", "C_K75": "calendar",
         "B_LINE": "block", "B_PULL": "block", "B_ENS": "block"}      # NAIVE / RW_VOL / RW_PLAIN / CYCLE_REPEAT use no trend


def pid(name): return name.replace("-", "_").replace(" ", "_")     # "B-ENS" -> "B_ENS", "CYCLE REPEAT" -> "CYCLE_REPEAT"


def label_for(cov):
    if cov is None: return "Range", "unmeasured"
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


def near_tails(rows, dates, h):
    """how often the weekly tests of near_high ended below / above the range, and the separate stretches they cover"""
    by = {r[0]: r for r in rows}; R = [by[d] for d in dates]
    return tails(len(R), sum(r[4] < r[1] for r in R), sum(r[4] > r[2] for r in R), h)


def tails(n, below, above, h):
    """n weekly tests overlap when h > 7 days: they cover n weeks, so n * 7 / h separate stretches (never more than n)"""
    return {"n": int(n), "below": int(below), "above": int(above), "separate": min(n, n * 7 / h)}


def long_tails(es, h):
    ds = [dt.date.fromisoformat(d) for d, _ in es]; n = lo = hi = 0
    for i, (_, e) in enumerate(es):
        b = wf_band(es, ds, i, h)
        if b: n += 1; lo += e > b[1]; hi += e < b[0]       # error = forecast - actual: a high error = the price ended below the range
    return tails(n, lo, hi, h)


def update_block(out, NJ, firsts):
    """rule 15: put RW_TERM in place at 1 and 3 months, recomputed with near_update.py's own functions and checked against its file"""
    D = NU.C.ZD(); assert str(D.days[D.last]) == out["data_end"], "near_update.py reads another data end"
    adopted = [h for h in NEAR if NJ["lengths"][str(h)]["adopted"]]; assert adopted == list(NU.ADOPT) == [30, 90], adopted
    out["nearterm"]["term"] = {"cycle": NJ["cycle_days"], "slow": NJ["slow_days"], "phi": NJ["phi"]}
    assert NJ["phi"] == out["nearterm"]["ewma_lambda"], "one lambda drives both"
    up = {"id": NJ["id"], "date": NJ["date"], "lengths": {}}
    for h in adopted:
        k = str(h); U = NJ["lengths"][k]; e = out["nearterm"]["horizons"][k]
        assert U["first_method"] == e["model"] == firsts[k] and U["meets_thresholds"], (h, U["first_method"], e["model"])
        sc = e["scorecard"]; r0 = sc["rows"][0]
        assert U["n"] == sc["tests"] and abs(U["first_score"] - r0["score"]) < 1e-12 and abs(U["first_held"] - r0["held"]) < 1e-12, (h, "not the first method's tests")
        parts = NU.setup(D, h, "term"); o = NU.R.origins_for(D, "W16", h); L, B, A = NU.score(D, o, h, parts, NU.CYCLE)
        assert len(o) == U["n"] and abs(L.mean() - U["score"]) < 1e-12 and abs(1 - B.mean() - A.mean() - U["held"]) < 1e-12, (h, float(L.mean()), U["score"])
        z = NU.pool_at(D, D.last, h, parts[2], NU.CYCLE); q = [float(NU.C.q_floor(z, p)) for p in (.1, .5, .9)]
        assert q == U["q"] and len(z) == U["q_n"] and float(parts[1][D.last]) == U["s_now"], (h, q, U["q"])
        width = sorted(10 ** (hi - lo) for lo, hi in (NU.band(D, t, h, parts, NU.CYCLE) for t in o))
        t0 = D.idx(dt.date.fromisoformat(LIVE_FROM)); dl = list(range(t0, D.last - h + 1))       # rule 6: daily tests since 2026-10-01
        rec = None
        if dl:
            _, b, a = NU.score(D, dl, h, parts, NU.CYCLE)
            rec = {"kind": "since", "from": LIVE_FROM, "n": len(dl), "held": float(1 - b.mean() - a.mean()), "below": int(b.sum()), "above": int(a.sum())}
        assert (rec is None) == (e["recent"] is None) and (rec is None or rec["n"] == e["recent"]["n"]), (h, rec, e["recent"])
        lab, kind = label_for(U["held"])
        up["lengths"][k] = {x: U[x] for x in ("n", "score", "first_method", "first_score", "diff", "ci90", "share", "held", "first_held", "below", "above", "first_below",
                                              "p_family", "family", "windows", "weekdays", "tried", "k", "s_now", "range_now", "first_range_now")}
        up["lengths"][k].update({"first_q": e["q"], "first_q_n": e["q_n"], "first_recent": e["recent"], "median_width": width[(len(width) - 1) // 2]})
        # the middle is today's price in both methods, so the typical miss and "ran high" are the first method's own
        sc["rows"].insert(0, {"id": NJ["id"], "score": U["score"], "held": U["held"], "miss": r0["miss"]})
        e.update({"model": NJ["id"], "q_kind": "term", "q": q, "q_n": U["q_n"], "range_label": lab, "coverage_kind": kind, "coverage": U["held"],
                  "recent": rec, "adopted": NJ["date"], "first_method": U["first_method"], "tails": tails(U["n"], B.sum(), A.sum(), h)})
    return up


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
        return {"min": lo[0], "min_date": lo[1], "max": hi[0], "max_date": hi[1], "n": len(g), "first": dates[0]}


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


def pool_ends(es, day, h, half=False):
    """rule 18: [lower, upper] on date `day` from the errors (actual - forecast) finished by then; None with fewer than 52 in either pool"""
    s16 = dt.date.fromisoformat(NEAR_WINDOWS[0][1]); done = [(u, v) for u, v in es if (day - u).days >= h]
    a = sorted(v for u, v in done if u >= s16); b = sorted(v for u, v in done if (day - u).days <= RANGE_WINDOW)
    if min(len(a), len(b)) < RANGE_MIN: return None
    q = lambda p, x: p[int(x * (len(p) - 1))]
    if half: return q(b, .25), q(b, .75)
    t = (1 - .8) / 2                    # as range_test.py computes 0.1 (0.09999999999999998: one place lower where N - 1 is a multiple of 10)
    return min(q(a, t), q(b, t)), q(b, 1 - t)


def ranges_block(out, RH):
    """rule 18: the tighter 80% range at 6 months and 1 year, and the 50% range where it held in 45% to 55% of the tests"""
    T, B = json.load(open(RANGE_TEST)), json.load(open(RANGE_ROBUST)); end = dt.date.fromisoformat(out["data_end"]); s16 = dt.date.fromisoformat(NEAR_WINDOWS[0][1])
    assert T["data_end"] == out["data_end"], "rule 18: range_test.json is for another data end"
    half = {x["length"]: x["50%"] for x in T["half"]}; R = {"date": "2026-12-21", "window": RANGE_WINDOW, "min_tests": RANGE_MIN, "used_at": list(RANGE_4Y), "half_rule": list(HALF_HELD), "lengths": {}}
    share = lambda n, lo, hi: 1 - (lo + hi) / n
    for E in T["eighty"]:
        h = E["length"]; k = str(h); e = out["long"]["horizons"][k]; H = RH["horizons"][k]; Z = sorted((z for z in B if z["length"] == h), key=lambda z: z["shift"]); Z0 = Z[0]["res"]; F = Z0["final"]; H4 = Z0["half 4y"]
        es = [(dt.date.fromisoformat(d), -v) for d, v in H["errors"][H["winner"]]]; mid = H["today_point"] if "today_point" in H else RH["today"][k]["point"]
        W = [(d, v, pool_ends(es, d, h), pool_ends(es, d, h, True)) for d, v in es if d >= s16]; W = [w for w in W if w[2]]; n = len(W)
        cnt = lambda j, X: (sum(w[1] < w[j][0] for w in X), sum(w[1] > w[j][1] for w in X))
        lo, hi = cnt(2, W); hlo, hhi = cnt(3, W); now, hnow = pool_ends(es, end, h), pool_ends(es, end, h, True)
        assert (n, lo, hi) == (F["n"], F["below"], F["above"]) and (n, hlo, hhi) == (H4["n"], H4["below"], H4["above"]) and n == E["n"], ("rule 18", h, n, lo, hi, F)
        for got, want in ((now, F["now"]), (hnow, H4["now"])): assert all(abs(mid * 10 ** g / w - 1) < 1e-9 for g, w in zip(got, want)), ("rule 18", h, got, want)
        width = [10 ** (w[2][1] - w[2][0]) for w in W]; assert abs(min(width) - F["narrowest"]) < 1e-9
        score = sum((b[1] - b[0]) + 10 * (max(b[0] - v, 0) + max(v - b[1], 0)) for _, v, b, _ in W) / n; assert abs(score - F["score"]) < 1e-9, ("rule 18", h, score, F["score"])
        r0 = E["rows"][0]; pool4 = sum((end - d).days <= RANGE_WINDOW for d, _ in es)
        first = {"band_log10": e["band_log10"], "range_label": e["range_label"], "coverage": e["coverage"], "coverage_n": e["coverage_n"], "tails": e["tails"],
                 "same_tests": {x: r0[x] for x in ("score", "held", "below", "above")}}
        keep = lambda r: {x: r[x] for x in ("n", "score", "held", "below", "above")}
        R["lengths"][k] = {"n": n, "first": E["first"], "separate": E["separate"], "versions": [{x: r[x] for x in ("version", "score", "later", "held", "below", "above", "p", "now", "passes")} for r in E["rows"]],
                           "final": {**keep(F), "later": F["later"], "now": F["now"], "width_now": 10 ** (now[1] - now[0]), "narrowest": F["narrowest"], "by_year": F["by_year"], "pool": pool4, "pool_separate": pool4 * 7 / h},
                           "windows": {w: keep(Z0[w]) for w in ("2y", "3y", "4y", "5y", "6y")},
                           "starts": [{"shift": z["shift"], "diff": z["res"]["final"]["score"] - z["res"]["today"]["score"], "held": z["res"]["final"]["held"], "diff_4y": z["res"]["4y"]["score"] - z["res"]["today"]["score"], "held_4y": z["res"]["4y"]["held"]} for z in Z],
                           "half_first": {x: half[h][x] for x in ("n", "held", "below", "above", "now")}}
        assert len(R["lengths"][k]["starts"]) == 7
        if h in RANGE_4Y:
            cov = share(n, lo, hi); lab, kind = label_for(cov); X = W[-LONG_RECENT:]; rl, rh = cnt(2, X)
            e.update({"first_range": first, "band_log10": list(now), "coverage": cov, "coverage_n": n, "range_label": lab, "coverage_kind": kind, "tails": tails(n, lo, hi, h), "adopted_range": R["date"],
                      "recent": {**e["recent"], "first": str(X[0][0]), "last": str(X[-1][0]), "held": LONG_RECENT - rl - rh, "below": rl, "above": rh, "high": sum(w[1] < 0 for w in X)}})
            half[h] = {"log10": list(hnow), **{x: H4[x] for x in ("n", "held", "below", "above", "now")}}
        else:
            r = sorted(-v for d, v in es if d >= s16); q = lambda x: r[int(x * (len(r) - 1))]; half[h] = {"log10": [-q(.75), -q(.25)], **half[h]}
    D = NU.C.ZD(); last = D.last
    for h in NEAR:                                                       # the page's own pools, by the same code as range_test.py
        e = out["nearterm"]["horizons"][str(h)]
        if e["q_kind"] == "term": parts = NU.setup(D, h, "term"); z = NU.pool_at(D, last, h, parts[2], NU.CYCLE)
        else: M = NU.C.shipped_model(h); us, zs = NU.C.z_pool_arrays(D, M, h); z = zs[us <= last - h]
        z = sorted(float(v) for v in z); q = lambda x: z[int(x * (len(z) - 1))]
        assert len(z) == e["q_n"] and abs(q(.1) - e["q"][0]) < 1e-9 and abs(q(.9) - e["q"][2]) < 1e-9, ("rule 18", h, len(z), q(.1), e["q"])
        half[h] = {"q": [q(.25), q(.75)], **half[h]}
    R["half"] = {}
    for h in NEAR + [180, 365]:
        v = half[h]; ok = HALF_HELD[0] <= v["held"] <= HALF_HELD[1]; assert abs(share(v["n"], v["below"], v["above"]) - v["held"]) < 1e-9, h
        R["half"][str(h)] = {**{x: v[x] for x in ("n", "held", "below", "above", "now")}, "shown": ok}
        if ok: (out["nearterm"] if h in NEAR else out["long"])["horizons"][str(h)]["half"] = {x: v[x] for x in ("q", "log10", "n", "held", "below", "above") if x in v}
    R["longer"] = {k: {"n": RH["horizons"][k]["coverage"]["checks"], "held": RH["horizons"][k]["coverage"]["share"]} for k in ("730", "1095")}      # why no tighter range past 1 year
    R["table"], R["notes"] = range_notes(R, out)
    return R


def range_notes(R, out):
    """the rebuild notes' and the README's section on rule 18: one text for both, every figure from the block above"""
    L = R["lengths"]; a, b = L["180"], L["365"]; us = lambda v: f"${v:,.0f}"; pc1 = lambda v: f"{v:.1%}"; sg = lambda v: f"{v:+.3f}".replace("-", "−"); N_ = {"1": "1 day", "7": "1 week", "30": "1 month", "90": "3 months", "180": "6 months", "365": "1 year"}
    W = {"2016": "test dates since July 2016", "2013": "test dates since January 2013", "4y": "last four years", "plain": "as they are", "vol": "scaled by jumpiness", "tails": "10th to 90th percentile", "short": "narrowest 80%"}
    words = lambda v: ", ".join(W[x] for x in v.split())
    table = [["Past errors, size, shape", "6 months: score", "held", "p", "1 year: score", "held", "p"]]
    for x, y in zip(a["versions"], b["versions"]):
        assert x["version"] == y["version"]; row = [words(x["version"]) + (" (the first range)" if x is a["versions"][0] else "")]
        for r in (x, y): row += [f"{r['score']:.4f}", pc1(r["held"]), "—" if r is a["versions"][0] or r is b["versions"][0] else f"{r['p']:.4f}"]
        table.append(row)
    fa, fb = a["final"], b["final"]; table.append(["13th version: upper end from the last four years, lower end the lower of two 10th percentiles", f"{fa['score']:.4f}", pc1(fa["held"]), "—", f"{fb['score']:.4f}", pc1(fb["held"]), "—"])
    four = lambda z: next(r for r in z["versions"] if r["version"] == "4y plain tails"); ok = {k: [r["version"] for r in L[k]["versions"] if r["passes"]] for k in L}
    assert ok == {"180": [], "365": ["4y plain tails"]}, "rule 18: rewrite the note on which versions passed"
    used = [str(h) for h in R["used_at"]]; H = R["half"]; shown = [N_[k] for k in H if H[k]["shown"]]; hid = [k for k in H if not H[k]["shown"]]; lst = lambda x: x[0] if len(x) == 1 else ", ".join(x[:-1]) + " and " + x[-1]
    old = lambda k: out["long"]["horizons"][k]["first_range"]["band_log10"]; mid = lambda k: L[k]["final"]["now"][0] / 10 ** out["long"]["horizons"][k]["band_log10"][0]
    worst = min(fb["by_year"].items(), key=lambda kv: kv[1][0]); st = lambda k, x: (min(s[x] for s in L[k]["starts"]), max(s[x] for s in L[k]["starts"])); lab = {k: out["long"]["horizons"][k]["range_label"] for k in L}
    n = [["What changed", f"the range at {lst([N_[k] for k in used])}, and a 50% range at {lst(shown)}. No middle changed. From the {out['data_end']} close, " + "; ".join(
            f"{N_[k]} was {us(mid(k) * 10 ** old(k)[0])} to {us(mid(k) * 10 ** old(k)[1])} and is now {us(L[k]['final']['now'][0])} to {us(L[k]['final']['now'][1])}" for k in used) + "."],
         ["When", "after the first results, on the same price history, because the first ranges were too wide to be useful. The twelve versions and the rule for replacing the first range were written down before those twelve were scored (range_test.py)."],
         ["The rule", f"err = actual − forecast (log10) at the weekly test dates. Upper end = Q_0.9 of the errors from test dates in the last {R['window']:,} days. Lower end = the lower of two values: Q_0.1 of those same errors, and Q_0.1 of the errors from test dates since 2016-07-10. "
          f"Range = middle + [lower end, upper end]. A past test uses only errors finished by its date and needs {R['min_tests']} or more in each pool."],
         ["The twelve versions", f"three sets of past errors × two sizes × two shapes, in the table, on {a['n']} weekly tests at 6 months and {b['n']} at 1 year. Score = the mean 80% interval score, lower is better. Scaled by jumpiness = each error divided by the average daily swing of the year before its test date, times today’s. p = the luck test of challenge_gate.py with all twelve versions in the pool. "
          "To replace the first range, a version needed a lower score, a lower score on the later half too, a held share of 75% to 85%, and p below 0.05."],
         ["What passed", f"at 1 year, one version: the last four years of errors, as they are, 10th to 90th percentile ({four(b)['score']:.4f} against {b['versions'][0]['score']:.4f}, held {pc1(four(b)['held'])}, {four(b)['below']} misses below and {four(b)['above']} above, p {four(b)['p']:.4f}). At 6 months, none: the same version scored {four(a)['score']:.4f} against {a['versions'][0]['score']:.4f} with p {four(a)['p']:.4f}, "
          f"but it held in {pc1(four(a)['held'])}, above the written limit of 85%."],
         ["The 13th version", f"the rule in use came from an independent review, after the twelve were scored. It keeps the lower end from rising when the last four years were kind. At 1 year it scored {fb['score']:.4f} and held in {pc1(fb['held'])} of {fb['n']} tests; at 6 months {fa['score']:.4f} and {pc1(fa['held'])} of {fa['n']}. It wasn’t in the luck test, so it has no p of its own."]]
    if "180" in used: n.append(["6 months missed the written limit", f"the range held in {pc1(fa['held'])} of its tests ({fa['below']} misses below, {fa['above']} above), over the 85% limit. It is used anyway because it held more often than the 80% it is built for. Its label is “{lab['180']}”, by the page’s own 75% to 85% rule."])
    n += [["What could be wrong at 1 year", f"{fb['below']} of the {fb['below'] + fb['above']} misses were prices below the range. The {fb['pool']} test dates in the last four years cover only {fb['pool_separate']:.1f} separate years. Today’s range (high ÷ low ×{fb['width_now']:.2f}) is slightly narrower than the narrowest one tested (×{fb['narrowest']:.2f}). "
           f"In the tests started in {worst[0]} it held in only {worst[1][0]:.0%} of {worst[1][1]}. The p of {four(b)['p']:.3f} clears 0.05, not the 0.0083 that CHALLENGE-RULES.md asks of a challenger."],
          ["Seven start days (report only)", "the weekly tests started on each of the seven days. " + " ".join(f"{N_[k]}: the score changed by {sg(st(k, 'diff')[1])} to {sg(st(k, 'diff')[0])} and the range held in {pc1(st(k, 'held')[0])} to {pc1(st(k, 'held')[1])}." for k in L)],
          ["Other window lengths (report only)", "10th to 90th percentile of the errors from the last 2, 3, 4, 5 and 6 years. " + " ".join(f"{N_[k]}: " + ", ".join(f"{w[0]} years {v['score']:.4f} (held {pc1(v['held'])})" for w, v in L[k]["windows"].items()) + "." for k in L) + " Four years scored best at both lengths."],
          ["The 50% range", "Q_0.25 and Q_0.75 in place of Q_0.1 and Q_0.9, from the same past errors" + (f" (at {lst([N_[k] for k in used])}, the last four years)" if used else "") + ". Share of tests it held: " + ", ".join(f"{N_[k]} {pc1(H[k]['held'])}" for k in H) + ". One rule decides: the page shows it where that share is 45% to 55%, so not at " + lst([N_[k] for k in hid]) + "."],
          ["2 years and longer", f"no tighter range and no 50% range. At 2 and 3 years the first range’s rule held in only {R['longer']['730']['held']:.0%} of {R['longer']['730']['n']} and {R['longer']['1095']['held']:.0%} of {R['longer']['1095']['n']} tests, so a narrower range at 5, 10 or 20 years would not be true."]]
    for k in L: assert min(L[k]["windows"], key=lambda w: L[k]["windows"][w]["score"]) == "4y", "rule 18: rewrite the note on window lengths"
    return table, n


def build(PN, RN, PH, RH):
    G = Gaps(os.path.join(DATA, f"coinmetrics-btc-{PN['data_end']}.json"))
    assert str(G.D.days[-1]) == PN["data_end"] and abs(G.D.P[-1] - PN["price_end"]) < 1e-6, "the data file is not the one the tests ran on"
    assert PN["data_end"] in DATA_SHA, "add the public data file's sha256 for this data end to DATA_SHA"
    out = {"schema": 14, "data_end": PN["data_end"], "data_sha": DATA_SHA[PN["data_end"]], "show": [str(h) for h in SHOW + [Y20]],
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
            "range_label": lab, "coverage_kind": kind, "coverage": cov, "coverage_n": T[code]["n"], "tails": near_tails(orows, gdates, h),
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
        tl = long_tails(es, h) if c["checks"] else None
        assert tl is None or (tl["n"], tl["n"] - tl["below"] - tl["above"]) == (c["checks"], c["hit"]), (h, tl, c)
        better = []
        for m, xr in R["report_only_excluded"].items():
            if xr["miss"] < xr["winner_miss"]:
                d0 = re.search(r"on (\d{4}-\d\d-\d\d)\)", R["excluded"][m]).group(1)
                better.append({"id": pid(m), "miss": xr["miss"], "winner_miss": xr["winner_miss"], "n": xr["n"], "of": W["n"], "missing_from": d0})
        tk = TREND.get(pid(win))
        out["long"]["horizons"][k] = {
            "model": pid(win), "band_log10": [-b["q90"], -b["q10"]], "range_label": lab, "coverage_kind": kind, "coverage": cov,
            "coverage_n": c["checks"], "tails": tl, "chosen_on": W["first"], "chosen_origins": W["n"], "high": high, "ran_high": high > HIGH_NOTE,
            "stretches": st, "few_stretches": st < FEW_STRETCHES, "scorecard": sc, "recent": recent, "excluded_better": better,
            "trend": tk, "gap_tested": G.tested(tk, [d for d, _ in es]) if tk else None, "gap_at_data_end": G.at(tk, PN["data_end"]) if tk else None}
    NJ = json.load(open(NEAR_UPDATE)); firsts = {h: e["model"] for h, e in out["nearterm"]["horizons"].items()}
    for h, e in out["nearterm"]["horizons"].items():
        assert abs(e["tails"]["n"] - e["tails"]["below"] - e["tails"]["above"] - e["coverage"] * e["coverage_n"]) < 1e-6, (h, e["tails"], e["coverage"])
    out["update"] = update_block(out, NJ, firsts)
    out["ranges"] = ranges_block(out, RH)
    out["selection"] = selection(RH)
    g15 = G.at("block", "2015-08-30"); out["deep_past"] = {"date": "2015-08-30", "gap": g15}      # said on the page: weekly test dates since 2016 only
    out["case"] = case_box(RH); out["challenges"] = dict(CHALLENGES)
    out["y20"] = y20_row(G, PN["data_end"])
    out["realized"] = realized_bears(os.path.join(DATA, f"coinmetrics-btc-{PN['data_end']}.json"), dt.date.fromisoformat(PN["data_end"]))
    out["zoo"] = zoo_block(out, NJ, firsts)
    out["chance"], out["curves"], out["grid"] = outside_checks(out, RH)
    out["front"] = front_block(out, G, NJ); out["front"]["proof"] = proof_block(out)
    return out


THIN = 10                  # rule 20: entries with fewer test dates than this at every length are named in the fine print
KNOWN_IDS = ("C_LINE", "CYCLE_REPEAT", "RAINBOW_2014")     # not S2F_PLANB: the rebuild fails its check (zoo/RESULTS.md)


def front_block(P, G, NJ):
    """rule 19 (see the docstring at the top): the numbers behind the page's short sentences, and the conditions under which they are true"""
    Z = json.load(open(os.path.join(ZOO, "results.json"))); D = G.D; day = [str(d) for d in D.days]; ent = lambda h: P["nearterm"]["horizons"].get(h) or P["long"]["horizons"][h]
    rows = {h: [r for r in (NJ["lengths"][h]["rivals"] if h in P["update"]["lengths"] else Z["lengths"][h]["rows"]) if r.get("bin")] for h in map(str, SHOW)}
    used = {ent(h)["model"] for h in rows} | {P["y20"]["model"]}; seen = {r["id"]: r for v in Z["lengths"].values() for r in v["rows"] if r.get("bin")}
    assert {i for i, r in seen.items() if r["family"] == "R"} == set(RP_OWN) and set(LEFT_OUT) == set(RP_OWN) | (used & set(seen)), ("rule 19: LEFT_OUT is not this project's rules plus the page's own methods", used & set(seen))
    tally = lambda rs: (lambda rv: {"of": len(rv), "better": sum(r["bin"] != "lower" for r in rv), "clear": sum(r["bin"] == "clearly worse" for r in rv), "close": sum(r["bin"] == "tied" for r in rv),
                                    "lower": sorted(r["id"] for r in rv if r["bin"] == "lower")})([r for r in rs if r["id"] not in LEFT_OUT])
    same = lambda rs, b: {k: sum(r["bin"] == k for r in rs) for k in ("clearly worse", "tied", "lower")} == b          # every entry, left out or not, as the zoo block has it
    counts, omitted, first = {}, {}, {}
    for h, rs in rows.items():
        assert all(r["diff"] < 0 if r["bin"] == "lower" else r["diff"] > 0 for r in rs if r["id"] != ent(h)["model"]), (h, "a tie counted as a better score")
        assert len(rs) == P["zoo"]["lengths"][h]["scored"] and same(rs, P["zoo"]["lengths"][h]["bins_all"]), h
        counts[h] = tally(rs); omitted[h] = [{k: r[k] for k in ("id", "bin", "diff", "ci90", "n")} for i in LEFT_OUT for r in rs if r["id"] == i and i != ent(h)["model"]]
        assert counts[h]["of"] == len(rs) - sum(r["id"] in LEFT_OUT for r in rs)
        assert counts[h]["better"] / counts[h]["of"] >= 0.75, f"rule 19: 'beat at least 3 out of 4' is not true at {h} days: {counts[h]}"
    for h in P["update"]["lengths"]:
        rs = [r for r in Z["lengths"][h]["rows"] if r.get("bin")]; assert same(rs, P["zoo"]["lengths"][h]["first"]["bins_all"]), h; first[h] = tally(rs)
    assert not counts[str(CASE_H)]["lower"], "rule 19: a rival scored lower at 1 year"
    sure = {h: [r["id"] for r in rs if r["id"] not in LEFT_OUT and r["bin"] == "lower" and r["ci90"][1] < 0] for h, rs in rows.items() if P["zoo"]["lengths"][h]["decided"]}
    assert not any(sure.values()), ("rule 19: 'matching or beating' is not true: an outside model did clearly better", sure)
    # DVOL is scored from 2022 on (PROTOCOL § 5), but it has values from March 2021: the lengths where it did clearly better on every one of its dates are named beside that sentence
    DB = json.load(open(os.path.join(HERE, "dvol_blend_test.json"))); assert DB["data_end"] == P["data_end"], "rule 19: dvol_blend_test.json is for another data end; run dvol_blend_test.py"
    for h, v in DB["lengths"].items():
        a, b = v["windows"]["W22"]["dvol vs page"], next(r for r in rows[h] if r["id"] == "DVOL")
        assert a["n"] == b["n"] and max(abs(x - y) for x, y in zip([a["diff"], *a["ci90"]], [b["diff"], *b["ci90"]])) < 1e-9, (h, "rule 19: dvol_blend_test.json and the rival tests disagree about DVOL")
    DW = json.load(open(os.path.join(HERE, "dvol_weekday_check.json"))); assert DW["data_end"] == P["data_end"], "rule 19: dvol_weekday_check.json is for another data end; run dvol_weekday_check.py"
    assert all(abs(DW["lengths"][h]["dvol vs page"]["by_weekday"]["Sunday"]["diff"] - v["windows"]["dvol"]["dvol vs page"]["diff"]) < 1e-12 for h, v in DB["lengths"].items()), "rule 19: the two DVOL checks disagree about the Sunday tests"
    dvol = [{"h": int(h), "n": r["n"], "from": r["first"], "diff": r["diff"], "ci90": r["ci90"], "all_days": DW["lengths"][h]["dvol vs page"]["all_days"]} for h, v in DB["lengths"].items() for r in [v["windows"]["dvol"]["dvol vs page"]] if r["ci90"][1] < 0]
    # the sweep's tests start on Sundays: what a test on every day gives, and which rivals did better on a single weekday (sweep_weekday_check.py)
    SW = json.load(open(os.path.join(HERE, "sweep_weekday_check.json"))); by1 = {r["id"]: r for r in rows[str(CASE_H)]}; assert SW["data_end"] == P["data_end"] and SW["h"] == CASE_H, "rule 19: sweep_weekday_check.json is for another data end or length; run sweep_weekday_check.py"
    assert all(v["by_weekday"]["Sunday"]["n"] == by1[i]["n"] and abs(v["by_weekday"]["Sunday"]["diff"] - by1[i]["diff"]) < 1e-12 for i, v in SW["models"].items()), "rule 19: sweep_weekday_check.json and the rival tests disagree about the Sunday tests"
    assert not set(SW["models"]) & set(LEFT_OUT) and len(SW["models"]) + len(SW["not_run_refit_models"]) == counts[str(CASE_H)]["of"], "rule 19: sweep_weekday_check.json covers other models"
    assert all(v["all_days"]["diff"] > 0 for v in SW["models"].values()), "rule 19: with a test every day a rival scores better at 1 year; the fine print says none does"
    cl = min(SW["models"], key=lambda i: SW["models"][i]["all_days"]["diff"] / SW["models"][i]["all_days"]["ours"]); a1 = SW["models"][cl]["all_days"]; wk = [(i, -w["diff"] / w["ours"]) for i, v in SW["models"].items() for w in v["by_weekday"].values() if w["diff"] < 0]
    sweep = {"run": len(SW["models"]), "rest": len(SW["not_run_refit_models"]), "closest": {"id": cl, "share": a1["diff"] / a1["ours"]}, "ahead": sorted({i for i, _ in wk}), "ahead_max": max((s for _, s in wk), default=0)}
    assert all(counts["30"][k] == counts["90"][k] for k in ("of", "better", "clear")), "rule 19: 1 month and 3 months no longer share one count"
    i0 = day.index(NEAR_WINDOWS[0][1]); ud = {}
    for h in UPDOWN:
        v = [D.P[i + h] / D.P[i] - 1 for i in range(i0, len(day) - h)]; up, dn = sum(x > 0 for x in v), sum(x < 0 for x in v)
        ud[str(h)] = {"n": len(v), "up": up / len(v), "down": dn / len(v), "separate": len(v) / h}
        assert up + dn == len(v) and 0.40 <= up / len(v) <= 0.60 and round(100 * up / len(v)) + round(100 * dn / len(v)) == 100, (h, ud[str(h)])
        assert NEAR_POINT.get(ent(str(h))["model"], "NAIVE") == "NAIVE" , (h, "the middle is not today's price")
    j = day.index(LIVE_FROM); ch = D.P[-1] / D.P[j] - 1
    ks = {}
    if any(ent(str(h))["model"] == "B_ENS" for h in LONG):
        t = len(day) - 1; p = PT.fit(G.A, "T2", t); e = G.A.y[:t + 1] - PT.g_in(G.A, "T2", p, t); s0 = D.window_start(t); y = float(e[t])
        for h in (h for h in LONG if ent(str(h))["model"] == "B_ENS"):
            pull, echo = PT.forecasts(G.A, "T2", p, t, [h], "144")[h]; gf = PT.g_fut(G.A, "T2", p, t, h, "144")
            left, k = (pull - gf) / y, (echo - gf - y) / float(e[s0 + h] - e[s0]); ks[str(h)] = {"gap_left": left, "k": k}
            assert -1 < left < 1 and abs(left) > 0.02 and 0 < k < 1, (h, left, k)      # left < 0: past gaps have on average ended on the other side of the curve; the fine print says so
    near = [h for h in map(str, SHOW) if int(h) <= 365]; ids = [i for _, _, x in ZOO_MVRV for i in x] + list(RP_OWN); by = {h: {r["id"]: r for r in rows[h]} for h in near}
    clear = [{"id": i, "h": h, "n": by[h][i]["n"]} for i in ids for h in near if by[h][i]["bin"] == "lower" and by[h][i]["ci90"][1] < 0]
    assert len(clear) <= 1, ("rule 19: reword the realized-price sentence", clear)
    zr = {h: next(r for r in Z["lengths"][h]["rows"] if r["id"] == "R1") for h in near}
    r1 = {h: {**{k: by[h]["R1"][k] for k in ("bin", "diff", "ci90", "n")}, "eff_blocks": zr[h]["eff_blocks"]} for h in near}
    assert not any(by[h][i].get("counted") for h in near for i in ids)
    known = {}
    for h in (str(x) for x in LONG if str(x) in rows):
        ctl = next(r for r in Z["lengths"][h]["rows"] if r["family"] == "control"); z = {r["id"]: r for r in rows[h]}; ours = 10 ** ctl["score"]
        ks_ = sorted(({"id": i, "miss": 10 ** z[i]["score"]} for i in KNOWN_IDS if i in z and z[i]["n"] == ctl["n"]), key=lambda x: x["miss"])
        assert all(abs(z[x["id"]]["shipped_score"] - ctl["score"]) < 1e-12 and x["miss"] > ours for x in ks_) and ks_, (h, ks_)
        sc = ent(h)["scorecard"]; me_ = next(r for r in sc["rows"] if r["role"] == "this")["miss"]; assert any(isinstance(v, float) and abs(v - ours) < 1e-9 for v in me_), (h, me_, ours)
        known[h] = {"n": ctl["n"], "ours": ours, "rows": ks_}
    return {"counts": counts, "left_out": omitted, "first": first, "updown": {"from": NEAR_WINDOWS[0][1], "lengths": ud}, "since": {"from": LIVE_FROM, "close": D.P[j], "last": D.P[-1], "change": ch},
            "dvol_long": dvol, "sweep_days": sweep, "replay": ks, "rp_ways": {"n": len(ids), "ids": ids, "clear": clear, "r1": r1}, "known": known}


def proof_block(P):
    """rule 20 (see the docstring at the top): the three numbers that open the case box, and what the fine print says about them"""
    raw = json.load(open(os.path.join(DATA, f"coinmetrics-btc-{P['data_end']}.json")))["data"]; blk = [r["time"][:10] for r in raw if r.get("BlkCnt")]
    px = [dt.date.fromisoformat(r["time"][:10]) for r in raw if r.get("PriceUSD")]
    assert all((b - a).days == 1 for a, b in zip(px, px[1:])) and str(px[-1]) == P["data_end"], "rule 20: a day without a price, or the prices stop before the data end"
    Z = json.load(open(os.path.join(ZOO, "results.json"))); ent, dates, left = {}, {}, {}
    for h, v in Z["lengths"].items():
        rs = [r for r in v["rows"] if r.get("bin")]; assert len(rs) == len({r["id"] for r in rs}) == P["zoo"]["lengths"][h]["scored"], (h, "rule 20: an entry scored twice")
        for r in rs:
            if r["id"] in LEFT_OUT: left[r["id"]] = left.get(r["id"], 0) + r["n"]
            else: ent[r["id"]] = r; dates.setdefault(r["id"], {})[h] = r["n"]
        assert sum(h in d for d in dates.values()) == P["front"]["counts"][h]["of"], (h, "rule 20: not the entries of rule 19")
    use = {**{h: e["model"] for b in ("nearterm", "long") for h, e in P[b]["horizons"].items()}, str(P["y20"]["h"]): P["y20"]["model"]}
    own = {i: [h for h in P["show"] if use[h] == i] for i in LEFT_OUT if i not in RP_OWN}; assert set(left) == set(LEFT_OUT) and all(own.values()), (left, own)
    top = {i: max(v.values()) for i, v in dates.items()}; thin = sorted(i for i in top if top[i] < THIN)
    assert 0 < len(ent) <= P["zoo"]["registered"] and all(v > 0 for d in dates.values() for v in d.values())
    return {"prices": len(px), "from": str(px[0]), "to": str(px[-1]), "blocks": len(blk), "blocks_from": blk[0], "models": len(ent), "scored": {h: P["front"]["counts"][h]["of"] for h in Z["lengths"]},
            "ideas": len({r["kin"] for r in ent.values()}), "left_out": {"rules": list(RP_OWN), "method": own, "forecasts": left},
            "thin": {"ids": thin, "n": sorted({n for i in thin for n in dates[i].values()})}, "forecasts": sum(n for d in dates.values() for n in d.values())}


def outside_checks(P, RH):
    """rule 16"""
    own = lambda h: (lambda R: (R["windows"][R["primary"]]["cand"][R["winner"]]))(RH["horizons"][str(h)])
    R = json.load(open(CHANCE)); L = {}
    for h, r in R["lengths"].items():
        assert r["n"] == own(h)["n"] and abs(r["miss"] - own(h)["miss"]) < 1e-9, f"rule 16: random_price_test.json has another method or data at {h} days"
        a, b = r["vs_stays_put"], r["vs_growth_no_pull"]
        L[h] = {"n": r["n"], "miss": r["miss"], "stays_put": r["stays_put"], "growth": r["growth_no_pull"], "p_stay": a["p"], "p_growth": b["p"],
                "best_stay": a.get("p_best_of_8"), "best_growth": b.get("p_best_of_8")}
    x_ = L[str(CASE_H)]["best_growth"] * R["paths"]; assert abs(x_ - round(x_)) < 1e-6, f"rule 16: {x_} simulated prices is not a whole number"
    chance = {"paths": R["paths"], "block": R["block"], "r2": R["r2_real"], "r2_random": dict(zip(("p5", "p50", "p95"), R["r2_random"])), "lengths": L,
              "sees_pull_max": max(v[k]["power"] for v in R["lengths"].values() for k in ("vs_stays_put", "vs_growth_no_pull")), "card": {"h": CASE_H, "count": round(x_)}}
    G = json.load(open(CURVES)); rows = []; assert G["data_end"] == P["data_end"], "rule 16: growth_curves.json is for another data end"
    for r in G["rows"]:
        if r["model"] != "metcalfe": assert r["n"] == own(r["length"])["n"] and abs(r["page_miss"] - own(r["length"])["miss"]) < 1e-9, r
        rows.append({k: r[k] for k in ("model", "length", "n", "miss", "page_miss", "diff", "ci90", "too_low", "in_20_years", "ceiling") if k in r})
        rows[-1]["interval_ok"] = r["length"] <= 365            # 5 and 10 years: under two separate stretches, so the bootstrap has nothing to redraw
        assert not rows[-1]["interval_ok"] or r["ci90"][0] < r["diff"] < r["ci90"][1], r
    grid = {}
    for h, v in P["update"]["lengths"].items():
        g = json.load(open(os.path.join(HERE, f"near_grid-{h}.json"))); w = [d["held"] for d in v["weekdays"]]
        assert abs(sum(w) / 7 - g["held_seven_weekdays"]) < 1e-9 and len(w) == 7, (h, w)
        three = [s["held"] for s in g["grid"] if s["name"].endswith("/ 3")]; assert len(three) == 25 and len(g["grid"]) >= g["settings"]
        grid[h] = {"settings": g["settings"], "better": g["better"], "diff": g["diff_range"], "rank": g["rank"], "held7": g["held_seven_weekdays"], "held7_min": min(w),
                   "three": [min(three), max(three)], "p": g["p_pooled"], "pooled": g["pooled"]}
    return chance, rows, grid


def log_rows(PN, PH, P):
    """rule 17: [(made_from, length_days, target_date, method, middle, low, high, note)] for this data end"""
    end = P["data_end"]; out = []; w = lambda v: str(int(round(v)))
    for h in NEAR:
        r = PN["ranges_end"][str(h)]; u = P["update"]["lengths"].get(str(h)); lo, hi = u["range_now"] if u else (r["low"], r["high"])
        out.append([end, str(h), r["date"], P["nearterm"]["horizons"][str(h)]["model"], w(r["point"]), w(lo), w(hi), ""])
    for h in LONG:
        r = PH["horizons"][str(h)]["today_reference"]; assert pid(r["model"]) == P["long"]["horizons"][str(h)]["model"]
        lo, hi = r["lo"], r["hi"]
        if h in RANGE_4Y: lo, hi = (r["point"] * 10 ** b for b in P["long"]["horizons"][str(h)]["band_log10"])      # rule 18
        out.append([end, str(h), r["date"], pid(r["model"]), w(r["point"]), w(lo), w(hi), ""])
    y = P["y20"]; a = y["at_data_end"]; out.append([end, str(y["h"]), y["date"], y["model"], w(a["point"]), w(a["lo"]), w(a["hi"]), "untested length"])
    if end == "2026-12-19":              # the ranges replaced on 2026-12-21
        for h in RANGE_4Y: r = PH["horizons"][str(h)]["today_reference"]; out.append([end, str(h), r["date"], pid(r["model"]), w(r["point"]), w(r["lo"]), w(r["hi"]), "first range, replaced 2026-12-21"])
        for h, u in P["update"]["lengths"].items():
            r = PN["ranges_end"][h]; out.append([end, h, r["date"], u["first_method"], w(r["point"]), *map(w, u["first_range_now"]), "replaced 2026-12-21"])
    for r in out: assert (dt.date.fromisoformat(r[2]) - dt.date.fromisoformat(end)).days == int(r[1]), r
    return out


def write_log(path, rows):
    side = os.path.splitext(path)[0] + ".check.json"; stop = lambda why: sys.exit(f"STOP: {why}. Nothing was written.")
    have = os.path.exists(path); old = open(path, "rb").read() if have else b""
    if have != os.path.exists(side): stop(f"{os.path.basename(path if side and os.path.exists(side) else side)} is missing")
    lines = list(csv.reader(io.StringIO(old.decode("utf-8")))) if have else [LOG_COLS]
    if have:
        k = json.load(open(side))
        if len(lines) - 1 != k["rows"]: stop(f"{path} has {len(lines) - 1} rows, its record says {k['rows']}")
        if hashlib.sha256(old).hexdigest() != k["sha256"]: stop(f"a line of {path} was changed since the last append")
        if lines[0] != LOG_COLS: stop("the columns differ")
    seen = {(r[0], r[2], r[4], r[8]): r for r in lines[1:]}; new = []; today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    for r in rows:
        o = seen.get((r[0], r[1], r[3], r[7]))
        if o is None: new.append([r[0], today] + r[1:])
        elif [o[0]] + o[2:] != r: stop(f"the logged row {o} differs from this build's {r}")
    if not new: print(f"{path}: nothing to add, {len(lines) - 1} rows checked"); return
    b = io.StringIO(); csv.writer(b, lineterminator="\n").writerows(new if have else [LOG_COLS] + new); text = old + b.getvalue().encode("utf-8")
    for p, d in ((path, text), (side, (json.dumps({"rows": len(lines) - 1 + len(new), "sha256": hashlib.sha256(text).hexdigest()}) + "\n").encode())):
        open(p + ".tmp", "wb").write(d); os.replace(p + ".tmp", p)
    print(f"{path}: added {len(new)} rows, {len(lines) - 1 + len(new)} in all")


def case_box(RH):
    """rule 10: the 1-year typical miss of the method shown, on the picking period's tests (rivals: rule 13)"""
    R = RH["horizons"][str(CASE_H)]; W = R["windows"][R["primary"]]; win = R["winner"]; cand = W["cand"]
    assert cand[win]["n"] == W["n"], "case box: the method shown was not scored on every test date"
    lit = CASE_LITERAL.get(RH["meta"]["data_through"])
    if lit:
        got = (W["n"], win, round(cand[win]["miss"], 2))
        assert got == lit, f"case box: {got} differs from the figures quoted {lit}"
    return {"h": CASE_H, "from": W["first"], "tests": W["n"], "this": {"id": pid(win), "miss": cand[win]["miss"]}}


def selection(RH):
    """rule 15: at 1 year, the lead of the method shown over the calendar version of the same method (typical miss, log10), 90% interval"""
    R = RH["horizons"][str(CASE_H)]; W = R["windows"][R["primary"]]; k = "published" if "published" in R else "previous"    # the public copy of test_horizons.py says previous
    v = W["vs_" + k]
    lead = W["cand"][R[k]]["med_abs"] - W["cand"][R["winner"]]["med_abs"]; assert abs(lead + v["gap"]) < 1e-12, (lead, v)
    return {"h": CASE_H, "this": pid(R["winner"]), "other": pid(R[k]), "miss": W["cand"][R["winner"]]["miss"], "other_miss": W["cand"][R[k]]["miss"],
            "lead": lead, "ci90": [-v["ci90"][1], -v["ci90"][0]], "n": W["n"]}


def zoo_block(P, NJ, firsts):
    """rule 13 (see the docstring at the top): the rival-model results of zoo/results.json, as found, for the page"""
    assert ZOO, "zoo/results.json not found beside this file or one level up"
    path = os.path.join(ZOO, "results.json"); Z = json.load(open(path)); M = Z["meta"]; PG = Z["page"]
    assert M["phase"] == "scoring" and M["data_end"] == P["data_end"] and M["coinmetrics_file_sha"] == P["data_sha"], "zoo/results.json is not a scoring run on this data file"
    listed = {(v["listed"]["listed"], v["listed"]["untestable"]) for v in PG["lengths"].values()}
    assert len(listed) == 1, listed
    n_listed, n_untest = listed.pop(); n_reg = len(Z["entries"])
    assert n_listed == n_reg + n_untest == len(Z["entries"]) + len(Z["untestable"]["untestable"]), (n_listed, n_reg, n_untest)
    method = {**{h: e["model"] for h, e in P["nearterm"]["horizons"].items()}, **{h: e["model"] for h, e in P["long"]["horizons"].items()}}
    assert NJ["results_sha"] == hashlib.sha256(open(path, "rb").read()).hexdigest() and NJ["coinmetrics_file_sha"] == P["data_sha"], "rule 15: near_update.json was made from other files (run near_update.py)"
    moved = {h for h in map(str, SHOW) if h in P["update"]["lengths"]}      # the checked exception: only these two lengths left the first method
    assert moved == {"30", "90"} == {h for h in firsts if firsts[h] != method[h]} and all(method[h] == NJ["id"] for h in moved), moved
    lengths = {}
    # why a scored row does not count, with the decidable gate set aside (as zoo/page_counts.py): the check result is per model,
    # so a model's "unverified" reason is read from any length where run.py printed it
    unv = {r["id"]: r["shown_because"] for v in Z["lengths"].values() for r in v["rows"] if (r.get("shown_because") or "").startswith("unverified")}
    def kind(r, elig):
        if r["id"] in elig: return "counts"
        if r["ours"]: return "ours at this length"
        if r["rule"] == "A-fixed": return "A-fixed"
        if r["family"] in ("B", "R"): return "family " + r["family"]
        return unv.get(r["id"], r["shown_because"])
    for h in map(str, SHOW):
        L = PG["lengths"][h]; c = L["counts"]
        assert L["shipped"] == (firsts[h] if h in moved else method[h]), (h, L["shipped"], method[h])
        assert all(v["n_models"] == len(v["models"]) for v in c.values()) and L["count_eligible"] == sum(v["n_models"] for v in c.values()), h
        low = {x["id"]: x for x in L["lower_case_box"]}
        assert sorted(low) == c["lower"]["models"], (h, sorted(low), c["lower"]["models"])
        miss = [i for i in low if i not in ZOO_GLOSS]; assert not miss, f"rule 13: add a plain gloss to ZOO_GLOSS for {miss} (named on the page)"
        decided = L["status"].startswith("decidable")
        assert decided == (L["reality_check_p"] is not None or not L["count_eligible"]) and decided == (L["shipped_eff_blocks"] >= 8), (h, L["status"])
        wstart = "2013-01-06" if L["window"] == "W13" else "2016-07-10"
        lengths[h] = {"shipped": L["shipped"], "scored": L["listed"]["scored"], "counted": L["count_eligible"], "counted_kin": L["count_eligible_kin"],
                      "worse": c["clearly worse"]["n_models"], "worse_kin": c["clearly worse"]["n_kin"], "tied": c["tied"]["n_models"],
                      "lower": [{"id": i, "name": ZOO_GLOSS[i][0], "note": ZOO_GLOSS[i][1], "start": low[i]["start"], "own_dates": low[i]["start"] != wstart,
                                 "n": low[i]["n"], "diff": low[i]["diff"], "ci90": low[i]["ci90"]} for i in c["lower"]["models"]],
                      "decided": decided, "eff_blocks": L["shipped_eff_blocks"], "rc_p": L["reality_check_p"], "window_start": wstart,
                      "parts": [{"id": x["id"], "bin": x["bin"]} for x in L["parts_of_ours"]]}
        # for the rebuild notes: every scored row's bin (counted or not), the lower rows that do not count, zero-width intervals
        sr = [r for r in Z["lengths"][h]["rows"] if r.get("bin")]
        assert len(sr) == L["listed"]["scored"], (h, len(sr), L["listed"]["scored"])
        elig = set(sum((v["models"] for v in c.values()), []))           # the page's count (5 and 10 years: would count if decidable)
        cn = [r for r in sr if r["id"] in elig]; assert len(cn) == len(elig), h
        assert all(r.get("counted") == decided for r in cn), h
        lengths[h].update({"bins_all": {b: sum(r["bin"] == b for r in sr) for b in ("clearly worse", "tied", "lower")},
                           "lower_other": [{"id": r["id"], "why": kind(r, elig), "decidable": r["decidable"], "diff": r["diff"],
                                            "ci90": r["ci90"], "n": r["n"], "start": r["start"]} for r in sr if r["bin"] == "lower" and r["id"] not in elig],
                           "zero_width": sum(r["ci90"][1] == r["ci90"][0] for r in cn), "n_origins": L["n_origins"]})
        if h in moved:                                                   # rule 15: the same rivals, now against RW_TERM
            NR = {r["id"]: r for r in NJ["lengths"][h]["rivals"]}; assert set(NR) == {r["id"] for r in sr}, h
            for r in sr: assert NR[r["id"]]["was"] == r["bin"] and NR[r["id"]]["counted"] == bool(r["counted"]) and NR[r["id"]]["n"] == r["n"], (h, r["id"])
            now = lambda b, only: [r for r in NJ["lengths"][h]["rivals"] if r["bin"] == b and (not only or r["counted"])]
            cnt = {b: {"n_models": len(v["models"]), "n_kin": len(v["kin"])} for b, v in NJ["lengths"][h]["counts"].items()}; low = now("lower", True)
            assert all(cnt[b]["n_models"] == len(now(b, True)) for b in ("clearly worse", "tied", "lower")) and sum(v["n_models"] for v in cnt.values()) == L["count_eligible"], h
            miss = [r["id"] for r in low if r["id"] not in ZOO_GLOSS]; assert not miss, f"rule 15: no gloss for {miss}"
            z = lengths[h]; z["first"] = {x: z[x] for x in ("shipped", "worse", "tied", "lower", "bins_all", "lower_other", "rc_p", "zero_width")}
            by = {r["id"]: r for r in sr}
            z.update({"shipped": NJ["id"], "worse": cnt["clearly worse"]["n_models"], "worse_kin": cnt["clearly worse"]["n_kin"], "tied": cnt["tied"]["n_models"],
                      "lower": [{"id": r["id"], "name": ZOO_GLOSS[r["id"]][0], "note": ZOO_GLOSS[r["id"]][1], "start": r["start"], "own_dates": r["start"] != wstart,
                                 "n": r["n"], "diff": r["diff"], "ci90": r["ci90"]} for r in low],
                      "bins_all": {b: len(now(b, False)) for b in ("clearly worse", "tied", "lower")}, "rc_p": None,
                      "lower_other": [{"id": r["id"], "why": kind(by[r["id"]], elig), "decidable": by[r["id"]]["decidable"], "diff": r["diff"], "ci90": r["ci90"],
                                       "n": r["n"], "start": r["start"]} for r in now("lower", False) if not r["counted"]],
                      "zero_width": sum(r["ci90"][1] == r["ci90"][0] for r in NJ["lengths"][h]["rivals"] if r["counted"])})
            assert z["bins_all"] == NJ["lengths"][h]["bins_all"], h
        if int(h) == CASE_H:
            lengths[h]["tied_all"] = [{"id": r["id"], "why": kind(r, elig), "decidable": r["decidable"]} for r in sr if r["bin"] == "tied"]
            assert all(x["why"] != "counts" for x in lengths[h]["tied_all"]) == (lengths[h]["tied"] == 0), h
    hd = Z["lengths"][str(CASE_H)]; cb = P["case"]
    assert hd["n_origins"] == cb["tests"] and abs(10 ** hd["shipped_score"] - cb["this"]["miss"]) < 1e-9, "rule 13: the zoo's 1-year tests are not rule 10's"
    # MVRV / realized-price entries (h <= 365): bins per length, grouped; every member of a group must have the same bins
    near = [h for h in map(str, SHOW) if int(h) <= 365]
    rows = {h: {r["id"]: dict(r) for r in Z["lengths"][h]["rows"]} for h in near}
    for h in moved:
        for r in NJ["lengths"][h]["rivals"]: rows[h][r["id"]]["bin"] = r["bin"]
    groups = []
    for key, label, ids in ZOO_MVRV:
        bins = [[rows[h][i].get("bin") for h in near] for i in ids]
        assert all(b == bins[0] for b in bins) and None not in bins[0], (key, ids, bins)
        assert not any(rows[h][i].get("counted") for h in near for i in ids), (key, "an MVRV entry counts")
        groups.append({"key": key, "label": label, "ids": list(ids), "bins": dict(zip(near, bins[0]))})
    r2 = [rows[h]["R2"] for h in near]; fw = {str(x["h"]): x for x in Z["r2_forward"]}; y1 = fw[str(CASE_H)]
    assert not any(r.get("decidable") or r.get("counted") for r in r2) and all(x["origin"] == P["data_end"] for x in fw.values())
    for h in moved:
        for r in NJ["lengths"][h]["rivals"]:
            if r["id"] == "R2": rows[h]["R2"].update(diff=r["diff"], ci90=r["ci90"], n=r["n"])
    r2b = {"diff": {h: rows[h]["R2"]["diff"] for h in near}, "ci90": {h: rows[h]["R2"]["ci90"] for h in near}, "bins": {h: rows[h]["R2"]["bin"] for h in near}, "n": [min(r["n"] for r in r2), max(r["n"] for r in r2)],
           "eff_blocks": [min(r["eff_blocks"] for r in r2), max(r["eff_blocks"] for r in r2)],
           "active": y1["regime"].startswith("MVRV<1"), "mvrv": y1["mvrv"], "origin": y1["origin"],
           "y1": {"point": y1["point_usd"], "low": y1["low_usd"], "high": y1["high_usd"], "target": y1["target"]}}
    # the 20-year listing (report only): every row with a value in exactly one group
    YL = Z["y20_listing"]; assert YL["origin"] == P["data_end"] and YL["days"] == Y20, (YL["origin"], YL["days"])
    vals = [r for r in YL["rows"] if r["usd"] is not None]; place = {}
    named = {i for g in ZOO_2046 for i in g[4]}
    for key, _, _, kins, ids in ZOO_2046:
        for r in vals:
            if (r["id"] in ids or (r["kin"] in kins and r["id"] not in named)) and not r["ours_long"]: place.setdefault(r["id"], []).append(key)
    ours = [r for r in vals if r["ours_long"]]
    assert len(ours) == 1 and ours[0]["id"] == "B_LINE" and abs(ours[0]["usd"] - P["y20"]["at_data_end"]["point"]) < 1e-6 * ours[0]["usd"], "rule 13: B-LINE's 2046 value is not the 20-year point"
    assert all(len(place.get(r["id"], [])) == 1 for r in vals if not r["ours_long"]), {r["id"]: place.get(r["id"]) for r in vals}
    g46 = [{"key": key, "one": one, "many": many, "usd": sorted(r["usd"] for r in vals if place.get(r["id"]) == [key]),
            "ids": sorted(r["id"] for r in vals if place.get(r["id"]) == [key])} for key, one, many, _, _ in ZOO_2046]
    assert all(g["usd"] for g in g46), "rule 13: an empty 20-year group"
    rcp = {h: v["first"]["rc_p"] if "first" in v else v["rc_p"] for h, v in lengths.items()}        # the first run's p, every length
    dp = [rcp[h] for h, v in lengths.items() if v["decided"] and rcp[h] is not None]
    # rule 14: the bar's strictness, measured by gate_audit.py from the zoo's own per-date losses (report only)
    G = json.load(open(GATE)); gsha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    assert G["results_sha"] == gsha and G["data_sha"] == P["data_sha"], "rule 14: gate_audit.json was made from another zoo/results.json (run gate_audit.py)"
    for h, g in G["lengths"].items():
        assert g["p_full"] == rcp[h] and lengths[h]["decided"], (h, g["p_full"], rcp[h])
        assert sorted(g["counted"]) == sorted(sum((v["models"] for v in PG["lengths"][h]["counts"].values()), [])), h
    assert set(G["lengths"]) == {h for h, v in lengths.items() if v["decided"]}, "rule 14: gate_audit.json does not cover every decided length"
    return {"results_sha": hashlib.sha256(open(path, "rb").read()).hexdigest(), "made_utc": M["made_utc"], "protocol": M["protocol"],
            "harness_sha": M["harness_sha"], "listed": n_listed, "registered": n_reg, "untestable": n_untest, "head": CASE_H,
            "lengths": lengths, "rc_p_range": [min(dp), max(dp)], "mvrv": groups, "r2": r2b,
            "gate": {"lengths": G["lengths"], "planted_ids": G["planted_ids"]},
            "y2046": {"date": YL["target"], "ours": ours[0]["usd"], "groups": g46, "no_value": [r["id"] for r in YL["rows"] if r["usd"] is None]},
            "results_url": ZOO_URL + "RESULTS.md", "untestable_url": ZOO_URL + "untestable.json",
            "protocol_url": ZOO_URL + "PROTOCOL.md", "contributing_url": ZOO_URL + "CONTRIBUTING.md"}


def realized_bears(path, end):
    """rule 12 (added 2026-12-21; report only, it decides nothing; this rule was written before any count was computed).
    How long past bear markets stayed below the realized price.
      - Realized price = PriceUSD / CapMVRVCur (Coin Metrics: market value / realized value), so a day is BELOW when
        CapMVRVCur < 1, i.e. the daily close is under the realized price. Only days carrying both fields are used.
      - Episode: below-days in date order, merged while the gap from one below-day to the next is under RP_GAP = 365
        calendar days; a gap of 365 days or more starts a new episode.
      - Today's run = the last episode if it is still open (its last below-day is under 365 days before the data's last
        day); it is reported on its own, never as a bear or a footnote, whatever its length. n = its below-day count
        (0 if there is no open episode).
      - Bear = a closed episode with at least RP_BEAR = 30 below-days. Closed episodes with fewer are footnotes (first
        below-day, last below-day, below-day count).
      - Per bear: first and last below-day; days below = the count of below-days (not the calendar span); lowest
        CapMVRVCur and its date (the first such date on a tie); calendar days from the first below-day to that low; and
        the price multiple PriceUSD(d + k) / PriceUSD(d) for k = 90, 180, 365 calendar days, where d = the bear's n-th
        below-day. A multiple is None (blank) when n = 0, when the bear has fewer than n below-days, or when d + k is after
        the data's last day (not yet matured).
      - Today: run start, last below-day, below-days so far (n), CapMVRVCur on the data's last day, lowest CapMVRVCur in the
        run so far and its date.
    Added AFTER the first count (2026-12-21; report only, changes no count): per bear, the longest gap between two of its
    below-days ("gap", calendar days) and the below-days after that gap ("gap_then", from "gap_from"). The first count put
    March 2020 (6 below-days) inside 2018-19, 346 days after 2019-04-01, so the page names any gap of RP_NOTE = 180 days or
    more beside the bear to make such a merge visible.
    Returns {rule, data_end, bears: [...], short: [...], today: {...}} (dates as YYYY-MM-DD, multiples as floats)."""
    rows = json.load(open(path))["data"]
    days = [(dt.date.fromisoformat(r["time"][:10]), float(r["PriceUSD"]), float(r["CapMVRVCur"])) for r in rows if r.get("PriceUSD") and r.get("CapMVRVCur")]
    assert days and days[-1][0] == end, (days[-1][0] if days else None, end)
    price = {d: p for d, p, _ in days}
    assert all((b[0] - a[0]).days == 1 for a, b in zip(days, days[1:])), "a missing day in the priced MVRV series"
    eps = []
    for d, p, m in days:
        if m >= 1: continue
        if eps and (d - eps[-1][-1][0]).days < RP_GAP: eps[-1].append((d, m))
        else: eps.append([(d, m)])
    run = eps[-1] if eps and (end - eps[-1][-1][0]).days < RP_GAP else []
    closed = eps[:-1] if run else eps
    n = len(run)
    def low(ep): return min(ep, key=lambda x: (x[1], x[0]))
    def name(a, b): return str(a.year) if a.year == b.year else f"{a.year}–{str(b.year)[2:]}"
    bears, short = [], []
    for ep in closed:
        a, b = ep[0][0], ep[-1][0]
        if len(ep) < RP_BEAR:
            short.append({"first": str(a), "last": str(b), "days": len(ep)}); continue
        lo = low(ep); d = ep[n - 1][0] if 0 < n <= len(ep) else None
        after = {str(k): (price[d + dt.timedelta(k)] / price[d] if d and d + dt.timedelta(k) <= end else None) for k in RP_AFTER}
        gi = max(range(1, len(ep)), key=lambda i: (ep[i][0] - ep[i - 1][0]).days)
        bears.append({"name": name(a, b), "first": str(a), "last": str(b), "days": len(ep), "low": lo[1], "low_date": str(lo[0]),
                      "to_low": (lo[0] - a).days, "day_n": str(d) if d else None, "after": after,
                      "gap": (ep[gi][0] - ep[gi - 1][0]).days, "gap_from": str(ep[gi][0]), "gap_then": len(ep) - gi})
    today = {"start": str(run[0][0]) if run else None, "last": str(run[-1][0]) if run else None, "days": n,
             "mvrv": days[-1][2], "low": low(run)[1] if run else None, "low_date": str(low(run)[0]) if run else None}
    return {"rule": {"gap": RP_GAP, "bear": RP_BEAR, "after": list(RP_AFTER), "note_gap": RP_NOTE}, "data_end": str(end), "bears": bears, "short": short, "today": today}


def prereg20_text():
    """rule 11: PREREG-20y section 6 sentences, verbatim from the spec file (label, range, bias, scale, failure)"""
    s = open(PREREG20, encoding="utf-8").read()
    sec = s[s.index("## 6. Page wording"):s.index("## 7.")]
    out = {}
    for key, tag in (("label", "Label"), ("range", "Range"), ("bias", "Bias"), ("scale", "Scale"), ("failure", "Failure")):
        m = re.findall(r"^- " + tag + r': "(.+)"\s*$', sec, re.M); assert len(m) == 1, (tag, m); out[key] = m[0]
    return out


def y20_row(G, data_end):
    """rule 11: the 20-year row from data/y20/results.json (see the docstring at the top)"""
    Y = json.load(open(os.path.join(DATA, "y20", "results.json")))
    sha = hashlib.sha256(open(PREREG20, "rb").read()).hexdigest()
    assert Y["prereg_sha"] == sha, "data/y20/results.json was not made under this PREREG-20y file"
    assert Y["data_end"] == data_end and Y["h"] == Y20 and Y["model"] == "B_LINE", (Y["data_end"], Y["h"], Y["model"])
    U, b, p = Y["union"], Y["band_log10"], Y["point"]
    assert b == [-U["q90"], -U["q10"]] and abs(Y["lo"] / (p * 10 ** b[0]) - 1) < 1e-12 and abs(Y["hi"] / (p * 10 ** b[1]) - 1) < 1e-12, "band does not match lo / hi"
    mm = Y["matched_middle"]; yrs = lambda h: round(h / 365.25)
    slots = {"min h": yrs(min(mm["hs"])), "max h": yrs(max(mm["hs"])), "first origin year": mm["origin_first"][:4],
             "last origin year": mm["origin_last"][:4], "stretches": round(mm["stretches"]), "N": round(100 * mm["high"])}
    text = prereg20_text()
    for k, v in text.items():
        for sk, sv in slots.items(): v = v.replace("{" + sk + "}", str(sv))
        left = set(re.findall(r"\{([^}]*)\}", v)); assert left <= {"matched middle", "k"}, (k, left); text[k] = v
    assert "{matched middle}" in text["bias"] and "{k}" in text["scale"]
    used = [Y["sets"][k] for k in U["used"]]
    first = min(dt.date.fromisoformat(s["origin_first"]) for s in used); last = max(dt.date.fromisoformat(s["origin_last"]) for s in used)
    dates = [str(first + dt.timedelta(7 * i)) for i in range((last - first).days // 7 + 1)]
    assert len(dates) == max(s["origins"] for s in used) == mm["origins"], ("origins behind the range are not one weekly grid", len(dates))
    gap_end = G.at("block", data_end); assert abs(gap_end - Y["gap_now"]) < 1e-12, (gap_end, Y["gap_now"])
    assert all(set(v["hs"]) <= set(Y20_LENGTHS) for v in Y["sets"].values()) and Y["sets"]["S_10"]["hs"] == [3652], "set lengths outside PREREG-20y section 4"
    return {"h": Y20, "date": Y["date"], "model": "B_LINE", "band_log10": b, "range_label": "Range", "coverage_kind": "unmeasured",
            "coverage": None, "coverage_n": 0, "high": mm["high"], "ran_high": False, "stretches": round(mm["stretches"], 2), "few_stretches": False,
            "scorecard": None, "recent": None, "excluded_better": [], "trend": "block", "gap_tested": G.tested("block", dates), "gap_at_data_end": gap_end,
            "at_data_end": {"point": p, "lo": Y["lo"], "hi": Y["hi"], "matched_middle": mm["value"], "k": Y["gold_multiple"]["point"]},
            "mid_log10": math.log10(mm["value"] / p), "supply": Y["supply_target"], "gold_usd": Y["gold_usd"], "slots": slots, "text": text,
            "prereg": os.path.basename(PREREG20), "prereg_sha": sha,
            # for the page's rebuild notes (full precision): today's three measures, the matched union and the supply height
            "ref": {"reach": Y["ref"]["e"], "step": Y["ref"]["dx"], "ratio": Y["ref"]["r"]}, "lengths": Y20_LENGTHS,
            "matched": {"n": mm["n"], "origins": mm["origins"], "stretches": mm["stretches"], "hs": mm["hs"]},
            "sets": {k: {"n": v["n"], "origins": v["origins"], "q10": v["q10"], "q90": v["q90"]} for k, v in Y["sets"].items()},
            "ten_year": ten_year(G, Y),
            "used": U["used"], "target_height": Y["target_height"]}


def ten_year(G, Y):
    """rule 15: the 10-year forecasts behind the low end (S_10), and how many match today on none of the three measures (0.7x to 1.3x)"""
    D = G.D; s = Y["sets"]["S_10"]; ref = Y["ref"]; days = {str(d): i for i, d in enumerate(D.days)}; i = days[s["origin_first"]]; n = none = reach = 0
    while D.days[i] <= dt.date.fromisoformat(s["origin_last"]):
        step = math.log10((D.height[i] + 144.0 * 3652) / D.height[i])
        m = {"e": step / math.log10(D.height[i] / D.height[0]), "dx": step, "r": 3652 / (D.days[i] - D.days[0]).days}
        ok = {k: 0.7 * ref[k] <= v <= 1.3 * ref[k] for k, v in m.items()}; n += 1; none += not any(ok.values()); reach += not ok["e"]; i += 7
    assert n == s["n"], (n, s["n"])
    return {"n": n, "match_none": none, "miss_reach": reach}


# ---------------------------------------------------------------- tables for method/README.md
TERM_NAME = "RW-TERM: price stays put, range from the last four years of swings, sized to recent and one-year jumpiness"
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
    a(f"Generated by `build_params.py --tables` from `data/nearterm/results.json`, `data/horizons/results.json`, `data/y20/results.json` and the data file (data through {PN['data_end']}, last close {usd(PN['price_end'])}).")
    a("")
    a("### 1 day to 3 months: what the page uses")
    a("")
    a("| length | method | range held (weekly tests since 2016-07-10) | label | recent record (daily tests since 2026-10-01) | from the last close |")
    a("|---|---|---|---|---|---|")
    for h in NEAR:
        e = P["nearterm"]["horizons"][str(h)]; r = dict(PN["ranges_end"][str(h)]); rc = e["recent"]; UH = P["update"]["lengths"].get(str(h))
        if UH: r["low"], r["high"] = UH["range_now"]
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
        UH = P["update"]["lengths"].get(str(h))
        if UH:
            e0 = P["nearterm"]["horizons"][str(h)]["scorecard"]["rows"][0]
            a(f"| {TERM_NAME} **(used since {P['update']['date']})** | {UH['n']} | {UH['score']:.4f} | {pc(UH['held'])} | {x(UH['median_width'])} | {x(e0['miss'])} |")
        for m in ["N0", "N3", "N4", "N6", "N1", "N2", "N2-WF", "N0-P16"]:
            s = T[m]; tag = (f" **(first method, until {P['update']['date']})**" if UH else " **(used)**") if m == ship else ""
            a(f"| {NNAME[m]}{tag} | {s['n']} | {s['mean_score']:.4f} | {pc(s['coverage'])} | {x(s['median_width'])} | {x(s['point_median_miss'])} |")
        a("")
        a("Post-hoc rows were added after the first results (labelled so in the test output); they could not change the pick unless they passed")
        a("their own stricter rule, and none did." + (f" RW-TERM came later, also after the results: see `UPDATE-{P['update']['date']}.md`." if UH else ""))
        a("")
    a("### How often the price ended outside the range, per tested length")
    a("")
    a("Weekly tests overlap when the length is over a week, so they cover far fewer separate stretches than tests.")
    a("")
    a("| length | tests with a range | ended below | ended above | separate stretches |")
    a("|---|---|---|---|---|")
    for h in SHOW:
        t = (P["nearterm"]["horizons"].get(str(h)) or P["long"]["horizons"][str(h)])["tails"]
        if t: a(f"| {DNAME.get(h) or LNAME[h]} | {t['n']} | {t['below']} ({pc(t['below'] / t['n'])}) | {t['above']} ({pc(t['above'] / t['n'])}) | {t['separate']:.1f} |")
    a("")
    a(f"6 months and 1 year: the range used since {P['ranges']['date']} (section \"Tighter ranges\" below)."); a("")
    FR = P["front"]; nm = lambda h: DNAME.get(int(h)) or LNAME[int(h)]
    a("### The counts and shares in the page's short sentences (`build_params.py` rule 19)"); a("")
    PF = FR["proof"]; LO = PF["left_out"]
    a("\"More accurate than\" and \"beat\" count the outside models and indicators scored at that length (published models, and public indicators run through")
    a("this project's correction rule) with a worse score than the page's method on the test dates both have, close calls included. C_LINE (the calendar")
    a("power law) and CYCLE_REPEAT are public models that the page's methods also use as parts; they are in the count."); a("")
    a("| length | others scored | page's method scored better than | of those, clearly | too close to call | scored lower than the page's method |"); a("|---|---|---|---|---|---|")
    for h, c in FR["counts"].items(): a(f"| {nm(h)} | {c['of']} | {c['better']} | {c['clear']} | {c['close']} | {len(c['lower'])}{': ' + ', '.join(c['lower']) if c['lower'] else ''} |")
    f4 = lambda v: f"{v:+.4f}".replace("-", "−"); a("")
    a(f"Left out of these counts, and of the {PF['models']} in the page's box: {' and '.join(LO['rules'])}, rules this project wrote, and {', '.join(LO['method'])}, the page's own method at "
      + ", ".join(nm(h) if int(h) != Y20 else "20 years" for h in LO["method"]["B_LINE"]) + f". `zoo/RESULTS.md` carries them ({PF['models'] + len(LEFT_OUT)} scored entries in all). Earlier versions of the page counted them. "
      "How they did against the page's method (below zero = the entry scored lower, so better):"); a("")
    a("| length | " + " | ".join(LEFT_OUT) + " |"); a("|---|" + "---|" * len(LEFT_OUT))
    for h, v in FR["left_out"].items():
        by_ = {q["id"]: q for q in v}; a(f"| {nm(h)} | " + " | ".join((f"{f4(by_[i]['diff'])} [{f4(by_[i]['ci90'][0])}, {f4(by_[i]['ci90'][1])}], {by_[i]['n']} tests ({ {'tied': 'too close to call'}.get(by_[i]['bin'], by_[i]['bin']) })" if i in by_
                                                                 else "the page's method" if i in LO["method"] else "not defined") for i in LEFT_OUT) + " |")
    a(""); a(f"Share of all start days since {FR['updown']['from']} on which the close was higher later: " + ", ".join(f"{nm(h)} {pc(v['up'])} of {v['n']:,} (about {v['separate']:,.0f} separate stretches)" for h, v in FR["updown"]["lengths"].items())
      + ". At these three lengths the middle forecast is today's price, because no method that moved it scored better by enough to pass the rule in use.")
    a(f"From the {FR['since']['from']} close to the {P['data_end']} close bitcoin changed by {pc(FR['since']['change'])}."); a("")
    w = FR["rp_ways"]; a(f"The realized price and MVRV were tested in {w['n']} ways: " + ", ".join(w["ids"]) + ". Scored clearly lower than the page's method: "
      + ("; ".join(f"{x['id']} at {nm(x['h'])} on {x['n']} tests" for x in w["clear"]) or "none") + ". R1 keeps today's price as the middle and takes its range from past days on the same side of the realized price; it is scored on days below it: "
      + "; ".join(f"{nm(h)} D {v['diff']:+.4f} [{v['ci90'][0]:+.4f}, {v['ci90'][1]:+.4f}], {v['n']} tests, {v['eff_blocks']} blocks" for h, v in w["r1"].items()) + ". Too few separate blocks to decide, and the rule was written after its outcomes were known, so it never counts."); a("")
    a("### The well-known models in the page's short table (`build_params.py` rule 19)"); a("")
    a("Typical miss as a percentage: \"off by 36%\" = ×1.36, so in half of the tests the higher of the forecast and the real price was at most 36% above the lower. Same test dates in every row of a column."); a("")
    KN = FR["known"]; a("| model | " + " | ".join(f"{nm(h)} ({v['n']} tests)" for h, v in KN.items()) + " |"); a("|---|" + "---|" * len(KN))
    a("| the page's method | " + " | ".join(f"{100 * (v['ours'] - 1):,.0f}%" for v in KN.values()) + " |")
    for i in KNOWN_IDS: a(f"| {i} | " + " | ".join(next((f"{100 * (x['miss'] - 1):,.0f}%" for x in v["rows"] if x["id"] == i), "not scored on these dates") for v in KN.values()) + " |")
    a(""); a("C_LINE = the calendar power law, refitted on every test date; CYCLE_REPEAT = a replay of the last 210,000 blocks; RAINBOW_2014 = the original 2014 rainbow regression with its published constants. Later published versions (such as SANTOSTASI_PL) are scored only from their publication on, so they are in the full list, not here. Stock-to-flow is left out of this table because the rebuild here does not reproduce its author's published slope."); a("")
    a("### 6 months to 10 years: every length tested (the page shows 6 months, 1 year, 5 years, 10 years)")
    a("")
    a("| length | chosen on (tests) | winner | typical miss | Cycle Repeat | price stays put | first range held | forecast above outcome | separate stretches | from the last close (first range) |")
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
    Q18 = P["ranges"]; a("### Tighter ranges (December 21, 2026)"); a("")
    a("Rule 18 of `build_params.py`; `range_test.py` (the twelve versions) and `range_robust.py` (the 13th version and the report-only checks), each with its `.json` output. A test ends below or above the range; \"held\" = the share that ended inside it."); a("")
    for i, r in enumerate(Q18["table"]):
        a("| " + " | ".join(r) + " |")
        if not i: a("|" + "---|" * len(r))
    a("")
    for t_, s_ in Q18["notes"]: a(f"- **{t_}:** {s_}")
    a("- **A detail for rebuilders:** in these two scripts 0.1 is computed as (1 − 0.8) ÷ 2, which a computer stores as 0.09999999999999998. Where N − 1 is a multiple of 10 it picks the error one place lower. With an exact 0.1 the 6-month score of the 13th version is 0.6321 instead of 0.6320; the tests held and today's ranges are the same.")
    a(""); a("The 50% range from the last close:"); a(""); a("| length | 50% range | held (weekly tests) | ended below | ended above | on the page |"); a("|---|---|---|---|---|---|")
    for k, v in Q18["half"].items(): a(f"| {DNAME.get(int(k)) or LNAME[int(k)]} | {usd(v['now'][0])} – {usd(v['now'][1])} | {pc(v['held'])} of {v['n']} | {v['below']} | {v['above']} | {'yes' if v['shown'] else 'no'} |")
    a("")
    a("### Today's gap to the trend vs the tested gaps")
    a("")
    a("Gap = log10 price minus the trend fitted on data up to that day (block clock for the B- methods, calendar for PULL-VOL), at every")
    a("test date of the period the method was picked on. The page's fine print (Limits of the tests) names the lengths where this gap lies outside the tested ones.")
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
    a("The last 12 finished weekly tests on the picking period, each against the range built only from the errors finished before it (the range used since 2026-12-21).")
    a("")
    a("| length | tests started | range held | missed below | missed above | forecast above the outcome |")
    a("|---|---|---|---|---|---|")
    for h in LONG:
        r = P["long"]["horizons"][str(h)]["recent"]
        if r: a(f"| {LNAME[h]} | {r['first']} to {r['last']} | {r['held']} of {r['n']} | {r['below']} | {r['above']} | {r['high']} of {r['n']} |")
    a("")
    Y = P["y20"]; Z = Y["at_data_end"]; Rs = json.load(open(os.path.join(DATA, "y20", "results.json")))
    a(f"### 20 years (untested; `{Y['prereg']}`, `y20.py`)")
    a("")
    a(f"B-LINE extended to {Y['h']:,} days from the last close: {usd(Z['point'])} on {Y['date']}; range {usd(Z['lo'])} – {usd(Z['hi'])} "
      f"(× 10^{Y['band_log10'][0]:+.4f} to × 10^{Y['band_log10'][1]:+.4f}: the lowest 10th and highest 90th percentile of the errors in the four sets below). "
      f"Matched middle {usd(Z['matched_middle'])} (ran high {Y['high']:.0%}); at the trend line all bitcoin = {Z['k']:.2f} × above-ground gold at today's value.")
    a("")
    a("| set | pairs | test dates | lengths (days) | started | outcomes | separate stretches | ran high | its own range |")
    a("|---|---|---|---|---|---|---|---|---|")
    for k in Rs["union"]["used"]:
        S_ = Rs["sets"][k]
        a(f"| {k}{' (sets the low end)' if k == Rs['union']['lo_set'] else ''}{' (sets the high end)' if k == Rs['union']['hi_set'] else ''} | {S_['n']} | {S_['origins']} | "
          f"{', '.join(str(h) for h in S_['hs'])} | {S_['origin_first']} to {S_['origin_last']} | {S_['out_first']} to {S_['out_last']} | {S_['stretches']:.2f} | {S_['high']:.0%} | "
          f"{usd(S_['own_range'][0])} – {usd(S_['own_range'][1])} |")
    a("")
    CH, CU = P["chance"], P["curves"]; hs = list(CH["lengths"]); N_ = {**DNAME, **LNAME}; p4 = lambda v: "—" if v is None else f"{v:.4f}"; col = lambda f: " | ".join(f(CH["lengths"][h]) for h in hs)
    a("### Could chance produce these leads? (`random_price_test.py`, report only)"); a("")
    a(f"{CH['paths']:,} simulated prices keep bitcoin's own fading growth (the block-clock line fitted to all the data) and the real size of every daily move around "
      f"that line. A fair coin flips the direction of each {CH['block']}-day block of moves, so drops and rallies last, nothing pulls the price back to the line, and the four-year cycle is gone. Each one goes "
      "through the page's own weekly tests. p = the share of simulated prices that give a lead at least as large as the real one. Lead = the comparison's typical miss minus the method's, in log10."); a("")
    a("| | " + " | ".join(N_[int(h)] for h in hs) + " |"); a("|---|" + "---|" * len(hs))
    for lab, f in (("weekly tests", lambda r: str(r["n"])), ("typical miss, the page's method", lambda r: x(r["miss"])), ("price stays put", lambda r: x(r["stays_put"])),
                   ("steady growth, no pull", lambda r: x(r["growth"])), ("p against price stays put", lambda r: p4(r["p_stay"])), ("p against steady growth", lambda r: p4(r["p_growth"])),
                   ("p against price stays put, best of 8", lambda r: p4(r["best_stay"])), ("p against steady growth, best of 8", lambda r: p4(r["best_growth"]))): a(f"| {lab} | {col(f)} |")
    c1, c2, c5, c10 = (CH["lengths"][k] for k in ("180", "365", "1826", "3652")); q = CH["r2_random"]; a("")
    a("Steady growth = the line's own growth added to the price on the test date. Best of 8 = each simulated price also picks its best of 8 methods: the calendar and block-clock versions of the line, "
      "the pull, the echo and their average. Six of those 8 are among the nine candidates the page's own pick chose from. The best-of-8 comparison was added after the first run."); a("")
    a(f"- At 6 months and 1 year the lead over steady growth is hard to get by chance ({p4(c1['best_growth'])} and {p4(c2['best_growth'])} with the best-of-8 pick). Against \"price stays put\" it is {p4(c1['best_stay'])} and {p4(c2['best_stay'])}.")
    a(f"- At 5 and 10 years a price with no pull at all gives leads this big fairly often (p {p4(c5['p_growth'])} and {p4(c10['p_growth'])} against steady growth, {p4(c5['p_stay'])} and {p4(c10['p_stay'])} against \"price stays put\"), so those records don't show a pull back to the line.")
    a(f"- The test is weak: when a real pull with a one-year half-life was built in, it saw it at most {CH['sees_pull_max']:.0%} of the time. So a high p isn't evidence against a pull.")
    a(f"- A good fit alone proves little. A straight line in log time fits these random prices almost as well (R² median {q['p50']:.3f}, 5th to 95th percentile {q['p5']:.3f} to {q['p95']:.3f}) as the real one ({CH['r2']:.3f})."); a("")
    CR = {(r["model"], r["length"]): r for r in CU}; sg = lambda v: f"{v:+.4f}".replace("-", "−")
    a("### Growth that levels off (`growth_curves.py`, report only)"); a("")
    a("QFILABS, [\"A good fit is not a law\"](https://qfilabs.ai/research/a-good-fit-is-not-a-law) (December 2026), shows that a Gompertz and a logistic curve, whose growth levels off, fit the past almost as well as a power law. "
      "Both were refitted at every weekly test date on the prices known then."); a("")
    a("| curve | length | tests | typical miss | the page's method | difference in log10 [90% interval] | tests too low |"); a("|---|---|---|---|---|---|---|")
    for r in CU:
        a(f"| {r['model'].capitalize()} | {LNAME[r['length']]} | {r['n']} | {x(r['miss'])} | {x(r['page_miss'])} | {sg(r['diff'])} {'[' + ', '.join(map(sg, r['ci90'])) + ']' if r['interval_ok'] else '(no usable interval)'} | {r['too_low']:.0%} |")
    g_, l_ = CR[("gompertz", 365)], CR[("logistic", 365)]; m1, m5 = CR[("metcalfe", 365)], CR[("metcalfe", 1826)]; a("")
    a("At 5 and 10 years the tests cover under two separate stretches, too few for a bootstrap interval."); a("")
    a(f"- Refitted on the data through {P['data_end']}, the curves level off at about {usd(round(g_['ceiling'], -3))} (Gompertz) and {usd(round(l_['ceiling'], -3))} (logistic). They give about {usd(round(g_['in_20_years'], -3))} and {usd(round(l_['in_20_years'], -3))} in 20 years, against {usd(P['y20']['at_data_end']['point'])} on the page's 20-year trend line. The fits are loosely pinned: an independent refit of the Gompertz curve levelled off between $184,000 and $193,000.")
    a("- They forecast far too low in past tests. They remain the clearest way the 5-, 10- and 20-year figures could be far too high.")
    a(f"- Metcalfe row: `zoo/untestable.json` says the Metcalfe part of Wheatley, Sornette and others is \"not stated\". It is stated: ln(market cap) = 1.51 + 1.69 ln(active addresses) ([paper](https://doi.org/10.1098/rsos.180538)). Scored on test dates after its publication (2019-06-05), with addresses held flat, its typical miss is {x(m1['miss'])} at 1 year and {x(m5['miss'])} at 5 years.")
    a(f"- All three were scored here after the first run. The Gompertz curve and this Metcalfe formula aren't among the {FR['proof']['models']} tested or the {P['zoo']['listed']} listed on the page; the paper behind the formula is listed as untestable (LPPLS_SORNETTE). The logistic curve is the formula the first run scored as LOGGROWTH_GENERIC, fitted here with other fitting steps, so its figures differ a little."); a("")
    if os.path.exists(EMA100):                                     # README only; the page's settings never read it
        E1 = json.load(open(EMA100)); assert E1["data_end"] == P["data_end"], "ema100_test.json is for another data end"; Q = E1["depth"]; ER = {(r["model"], r["length"]): r for r in E1["rows"]}
        a("### The 100-week average cycle map (`ema100_test.py`, report only)"); a("")
        a(f"PlanC's [cycle map]({E1['source']}) (December 21, 2026) tracks cycle lows with a 100-week exponential average, a line 50% below it and a progress gauge. It states no price forecast. "
          "So the average was tested as an anchor and as a signal, and the gauge as a signal, with the rules this project uses for every average and indicator. The rules were written before scoring, but not registered here first. "
          f"It isn't among the {FR['proof']['models']} tested or the {P['zoo']['listed']} listed on the page."); a("")
        a("| length | tests | the page's method | average as anchor | average as signal | gauge as signal (tests; the page's method on them) |"); a("|---|---|---|---|---|---|")
        fm = lambda h, v: f"{v:.4f}" if h <= 90 else f"×{10 ** v:.2f}"
        for h in (1, 7, 30, 90, 180, 365):
            A1, G1, M1 = (ER[(m, h)] for m in ("EMA100W", "EMA100W_GAP", "CYCLE_MAP")); a(f"| {({1: '1 day', 7: '1 week', 30: '1 month', 90: '3 months', 180: '6 months', 365: '1 year'})[h]} | {A1['n']} | {fm(h, A1['page'])} | {fm(h, A1['score'])} ({A1['bin']}) | {fm(h, G1['score'])} ({G1['bin']}) | {fm(h, M1['score'])} ({M1['bin']}; {M1['n']}; {fm(h, M1['page'])}) |")
        lo = [r for r in E1["rows"] if r["n"] and r["diff"] < 0]; assert all(r["length"] == 1 and r["ci90"][1] > 0 for r in lo) and all(ER[("EMA100W", h)]["bin"] == "clearly worse" for h in (1, 7, 30, 90, 180, 365)), "rewrite the sentences below"
        a(""); a("1 day to 3 months: 80% interval score. 6 months and 1 year: typical miss. Lower is better."); a("")
        a("- As an anchor it did clearly worse at every length. From 1 week on, no version scored lower than the page's method. At 1 day the signal versions scored lower by less than 0.0003, and every interval includes zero.")
        a(f"- The rebuild matches 14 averages printed in the source's video to within 0.1%, and its depth at all four lows (51.9%, 44.9%, 48.3% and 44.5% below).")
        a(f"- 100 weeks isn't special. Of {Q['EMA']['tried']} exponential averages from 30 to 208 weeks, it ranks {Q['EMA']['rank_100']}th for the steadiest depth, and every length from {Q['EMA']['within_a_point'][0]} to {Q['EMA']['within_a_point'][1]} weeks is within one point of the best. Four lows can't separate them.")
        a(f"- The gauge in the source uses the average length of all three finished cycles, also on dates when they hadn't finished. The version scored here uses only cycles finished by each date.")
        a(f"- On {P['data_end']} the average was {usd(round(Q['average_now'], -2))}, the line 50% below it {usd(round(Q['half'], -2))}, and the price {Q['below']:.0f}% below the average."); a("")
    RP = P["realized"]; T_ = RP["today"]
    a("### How long past bear markets stayed below the realized price (report only; `build_params.py` rule 12)")
    a("")
    a(f"Realized price = PriceUSD ÷ CapMVRVCur. Below-days less than {RP['rule']['gap']} days apart are one episode; a bear = a finished episode with at least "
      f"{RP['rule']['bear']} below-days. Price multiples run from each bear's {T_['days']}th below-day (today's count), {', '.join(str(k) for k in RP['rule']['after'])} days later.")
    a("")
    a("| bear | first day below | last day below | days below | lowest price ÷ realized price (date) | days to that low | " + " | ".join(f"×price +{k} d" for k in RP["rule"]["after"]) + " | longest gap inside |")
    a("|---|---|---|---|---|---|" + "---|" * len(RP["rule"]["after"]) + "---|")
    for b in RP["bears"]:
        a(f"| {b['name']} | {b['first']} | {b['last']} | {b['days']} | {b['low']:.3f} ({b['low_date']}) | {b['to_low']} | "
          + " | ".join("—" if b["after"][str(k)] is None else f"×{b['after'][str(k)]:.2f}" for k in RP["rule"]["after"]) + f" | {b['gap']} d (then {b['gap_then']} days from {b['gap_from']}) |")
    a(f"| now (data end {RP['data_end']}) | {T_['start']} | {T_['last']} | {T_['days']} so far | {T_['low']:.3f} ({T_['low_date']}) | — | " + " | ".join("—" for _ in RP["rule"]["after"])
      + f" | price ÷ realized price on {RP['data_end']}: {T_['mvrv']:.3f} |")
    a("")
    if RP["short"]: a("Shorter episodes (under the bear minimum): " + "; ".join(f"{x['first']} to {x['last']} ({x['days']} days)" for x in RP["short"]) + ".")
    else: a("Shorter finished episodes (under the bear minimum): none.")
    a("")
    return L


def main():
    a = sys.argv
    PN, RN, PH, RH = load()
    P = build(PN, RN, PH, RH)
    if "--log" in a: write_log(a[a.index("--log") + 1], log_rows(PN, PH, P)); return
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
    L = P["long"]["horizons"]; g = L["365"]; cb = P["case"]; Zb = P["zoo"]
    print(f"VERIFIED: case box (1 year, {cb['tests']} weekly tests since {cb['from']}): {cb['this']['id']} ×{cb['this']['miss']:.4f}; challenges {P['challenges']}")
    print(f"VERIFIED: zoo (results sha {Zb['results_sha'][:12]}): listed {Zb['listed']} = {Zb['registered']} registered + {Zb['untestable']} untestable; "
          + " · ".join(f"{h} d scored {v['scored']} counted {v['counted']} worse {v['worse']} tied {v['tied']} lower {[x['id'] for x in v['lower']]}"
                       + ("" if v["decided"] else " (undecided)") for h, v in Zb["lengths"].items()) + f"; reality-check p {Zb['rc_p_range']}")
    pf = P["front"]["proof"]; print(f"VERIFIED: rule 20: {pf['prices']:,} daily prices {pf['from']}..{pf['to']}, {pf['models']} outside models and indicators scored {pf['scored']}, {pf['forecasts']:,} test forecasts; {pf['ideas']} ideas, "
          f"left out {pf['left_out']}, few dates {pf['thin']}, {pf['blocks']:,} block counts from {pf['blocks_from']}")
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
    Y = P["y20"]; Z = Y["at_data_end"]; g = Y["gap_tested"]
    print(f"  {Y['h']:>4} d  {Y['model']:9s} {Y['range_label']:13s} untested: point ${Z['point']:,.0f}, range ${Z['lo']:,.0f} – ${Z['hi']:,.0f}, matched middle ${Z['matched_middle']:,.0f}, "
          f"gold ×{Z['k']:.3f}, slots {Y['slots']}  gap today {Y['gap_at_data_end']:+.4f} vs tested {g['min']:+.4f}..{g['max']:+.4f} ({g['n']} origins) -> "
          f"{'OUTSIDE' if not g['min'] <= Y['gap_at_data_end'] <= g['max'] else 'inside'}")
    for h, v in P["update"]["lengths"].items():
        z = Zb["lengths"][h]; print(f"VERIFIED: update {h} d {P['update']['id']}: score {v['score']:.4f} vs {v['first_score']:.4f}, held {v['held']:.1%}, recent {P['nearterm']['horizons'][h]['recent']}, now {[round(q) for q in v['range_now']]}, rivals {z['bins_all']}, lower {[q['id'] for q in z['lower']]}, other lower {[q['id'] for q in z['lower_other']]}")
    for h, v in P["ranges"]["lengths"].items(): e = L[h]; f = v["final"]; print(f"VERIFIED: rule 18 {h} d {'in use' if int(h) in RANGE_4Y else 'NOT in use'}: {e['range_label']} held {e['coverage']:.1%} of {e['coverage_n']}; 13th version score {f['score']:.4f} vs {v['versions'][0]['score']:.4f}, now ${f['now'][0]:,.0f} to ${f['now'][1]:,.0f}")
    print("VERIFIED: 50% range " + ", ".join(f"{h} d held {v['held']:.1%}{'' if v['shown'] else ' (not shown)'}" for h, v in P["ranges"]["half"].items()))
    print("tails", {h: (P["nearterm"]["horizons"].get(str(h)) or P["long"]["horizons"][str(h)])["tails"] for h in SHOW}); print("selection", P["selection"], "deep past", P["deep_past"], "ten_year", Y["ten_year"])
    RP = P["realized"]; T_ = RP["today"]
    print(f"realized price (rule 12): today's run from {T_['start']}, {T_['days']} below-days through {RP['data_end']}, price ÷ realized {T_['mvrv']:.3f} (lowest {T_['low']:.3f} on {T_['low_date']})")
    for b in RP["bears"]:
        print(f"  {b['name']:8s} {b['first']} .. {b['last']}  {b['days']:>3} days below  lowest {b['low']:.3f} on {b['low_date']} ({b['to_low']} days in)  "
              f"from day {T_['days']} ({b['day_n']}): " + " ".join(f"+{k}d ×{b['after'][str(k)]:.3f}" if b["after"][str(k)] is not None else f"+{k}d —" for k in RP["rule"]["after"])
              + f"  longest gap {b['gap']} d (then {b['gap_then']} days from {b['gap_from']})")
    print("  shorter episodes:", RP["short"] or "none")


if __name__ == "__main__":
    main()
