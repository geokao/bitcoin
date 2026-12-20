"""Near-term range test (7 / 30 / 90 days) — implements PREREG-nearterm-2026-12-20.md exactly (a spec frozen before any result;
the copy beside this file has people's names, AI tool names and private file references removed).
Post-hoc, labelled so: its ADDENDUM (models N2-WF, N0-P16) and ADDENDUM 2 (h = 1 day for every model) run in the same pass;
the original 7/30/90-day outputs are generated from the original models/horizons only, so they reproduce unchanged.
Walk-forward: every point, sigma, quantile pool and error pool at origin t reads data <= t only (pool members u need u+h <= t).
Errors in log10, forecast - actual, actual = y[t+h]. Pure Python + numpy.

Usage: python3 test_nearterm.py   (not -I: numpy lives in the user site-packages, which -I hides)
Needs: data/coinmetrics-btc-2026-12-19.json (python3 get_data.py --end 2026-12-19).
Writes: data/RESULTS-nearterm-2026-12-20.md · data/nearterm/results.json · data/params-nearterm.json
Controls that compare against private stored files print SKIPPED when those files are absent; the look-ahead and scorer controls always run.
"""
import sys, os, json, math, time, tempfile, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import core
# N2 FIXED BAND: 10th / 50th / 90th percentiles of the ensemble's 90-day errors (forecast - actual, log10) from an earlier
# full-history backtest file (private; it saw outcomes after each test date, so N2 is flattered). Kept here as fixed numbers.
FIXED_Q90 = (-0.18460903806971185, 0.024516109208135184, 0.19078582758952045)

T_START = time.time()
DATAF = os.path.join(HERE, "data", "coinmetrics-btc-2026-12-19.json")
OLDF = os.path.join(HERE, "data", "coinmetrics-btc-2026-11-07.json")      # the data the stored errors were made on
STORED = os.path.join(HERE, "data", "errors-ensemble-backtest.json")
OUT_MD = os.path.join(HERE, "data", "RESULTS-nearterm-2026-12-20.md")
OUT_DIR = os.path.join(HERE, "data", "nearterm"); OUT_JSON = os.path.join(OUT_DIR, "results.json")
OUT_PARAMS = os.path.join(HERE, "data", "params-nearterm.json")

HS_ORIG = [7, 30, 90]                        # the frozen PREREG horizons (the original outputs print these only)
HS = [1] + HS_ORIG                           # ADDENDUM 2 (post-hoc): + 1 day for every model
LAM = 0.94                                   # RiskMetrics daily default, a priori
POOL0 = dt.date(2011, 1, 1)                  # daily pool start (vol-scaled bands, N3)
GRID0 = dt.date(2016, 7, 10)
WINDOWS = [("W16", dt.date(2016, 7, 10)), ("W19", dt.date(2019, 1, 6)), ("W22", dt.date(2022, 1, 2))]
LIVE0 = dt.date(2026, 10, 1)
CUTS = [dt.date(2016, 7, 10), dt.date(2018, 12, 16), dt.date(2020, 5, 10), dt.date(2022, 6, 19), dt.date(2024, 9, 29)]
MODELS = ["N0", "N3", "N4", "N6", "N1", "N2"]
NAME = {"N0": "RW-VOL", "N3": "RW-PLAIN", "N4": "ENS-VOL", "N6": "PULL-VOL", "N1": "CYCLE REPEAT", "N2": "FIXED BAND",
        "N2-WF": "WALK-FORWARD BAND", "N0-P16": "RW-VOL, z pool from 2016"}
ADD = ["N2-WF", "N0-P16"]                    # ADDENDUM (post-hoc)
P16 = dt.date(2016, 7, 10)                   # N0-P16 z-pool start
VOL = ("N0", "N4", "N6")
CHALLENGERS = ["N3", "N4", "N6"]
SIMPLICITY = ["N0", "N3", "N6", "N4"]       # tie-break order (simplest first), used only if two challengers both qualify
SEED, DRAWS, BLOCK = 20261220, 2000, {1: 13, 7: 13, 30: 13, 90: 26}
ALPHA = 0.2                                  # 80% interval -> Winkler penalty 2/alpha = 10


def q_floor(sorted_pool, p):
    """index int(p*(N-1)) on the sorted pool."""
    return float(sorted_pool[int(p * (len(sorted_pool) - 1))])


# ---------------------------------------------------------------- per-data build (all daily origins from 2011-01-01)
def build(D):
    T = len(D.days) - 1; u0 = D.idx(POOL0)
    # EWMA sigma of daily log10 returns, seeded with the variance of the first 30 returns (r_1..r_30), one sequential pass
    r = [D.y[i] - D.y[i - 1] for i in range(1, T + 1)]          # r[i-1] = return on day i
    first = r[:30]; mu = sum(first) / 30.0
    sig2 = [None] * (T + 1); sig2[30] = sum((v - mu) ** 2 for v in first) / 30.0
    for i in range(31, T + 1):
        sig2[i] = LAM * sig2[i - 1] + (1 - LAM) * r[i - 1] ** 2
    sig = [None if v is None else math.sqrt(v) for v in sig2]
    # prefix sums (sequential cumsum => a prefix of the data gives bit-identical values) for the trend-pull autocorrelation
    Y = np.array(D.y, dtype=float); X = np.array(D.X, dtype=float)
    PA = np.cumsum(Y).tolist(); PB = np.cumsum(X).tolist()
    LAG = {}
    for h in [0] + HS:
        LAG[h] = tuple(np.cumsum(p).tolist() for p in (Y[:T + 1 - h] * Y[h:], Y[:T + 1 - h] * X[h:], X[:T + 1 - h] * Y[h:], X[:T + 1 - h] * X[h:]))

    def rho(t, h, a, n):
        """= core.f_revert's sum(e_i e_{i+h}) / sum(e_i^2) over i = 0..t-h, expanded into prefix sums."""
        k = t - h; m = k + 1
        AA, AB, BA, BB = LAG[h]; AA0, AB0, BA0, BB0 = LAG[0]
        SA0, SB0 = PA[k], PB[k]
        SAh = PA[t] - PA[h - 1]; SBh = PB[t] - PB[h - 1]
        num = AA[k] - a * SA0 - n * AB[k] - a * SAh + a * a * m + a * n * SBh - n * BA[k] + a * n * SB0 + n * n * BB[k]
        den = AA0[k] - 2 * a * SA0 - 2 * n * AB0[k] + a * a * m + 2 * a * n * SB0 + n * n * BB0[k]
        return num / den

    pts = {m: {h: [None] * (T + 1) for h in HS} for m in ("N4", "N6", "N1")}
    shift1 = {h: [None] * (T + 1) for h in HS}                   # N1 control's failing variant: window start one day later
    for t in range(u0, T + 1):
        a, n = D.fit(t)
        ech = core.f_replay(D, t, damp=True)
        bb = core.f_bitbo(D, t)
        e_t = core.resid(D, a, n, t)
        s0 = D.window_start(t)
        for h in HS:
            pl = core.trend_at(D, a, n, t, h) + e_t * rho(t, h, a, n)
            ec = ech(h)
            pts["N6"][h][t] = pl
            pts["N4"][h][t] = (ec + pl) / 2                     # = backtest.py ENSEMBLE (REPLAY_DAMPED + revert) / 2
            pts["N1"][h][t] = bb(h)
            shift1[h][t] = D.y[t] + (D.y[s0 + 1 + h] - D.y[s0 + 1])
    # pools, indexed by origin u (nan where undefined)
    uv = next(i for i in range(T + 1) if D.height[i] - core.EPOCH_BLOCKS >= D.height[0])   # first genuine 210,000-block window
    z = {m: {} for m in VOL}; ret = {}; err1 = {}; errE = {}
    for h in HS:
        rt = math.sqrt(h)
        for m in VOL:
            arr = np.full(T + 1, np.nan)
            for u in range(u0, T - h + 1):
                p = D.y[u] if m == "N0" else pts[m][h][u]
                arr[u] = (D.y[u + h] - p) / (sig[u] * rt)
            z[m][h] = arr
        arr = np.full(T + 1, np.nan)
        for u in range(u0, T - h + 1): arr[u] = D.y[u + h] - D.y[u]
        ret[h] = arr
        arr = np.full(T + 1, np.nan)
        for u in range(max(u0, uv), T - h + 1): arr[u] = pts["N1"][h][u] - D.y[u + h]
        err1[h] = arr
        arr = np.full(T + 1, np.nan)                            # ADDENDUM N2-WF: ENSEMBLE's own errors, pool from 2014-01-06 (as N1)
        for u in range(max(u0, uv), T - h + 1): arr[u] = pts["N4"][h][u] - D.y[u + h]
        errE[h] = arr
    return {"D": D, "T": T, "u0": u0, "uv": uv, "sig": sig, "pts": pts, "shift1": shift1, "z": z, "ret": ret, "err1": err1,
            "errE": errE, "p16": D.idx(P16)}


def interval(B, m, h, t, leak=False):
    """(L, U, point) in log10 at origin t. leak=True is the injected look-ahead: pool members u <= t (u+h may exceed t)."""
    D, T = B["D"], B["T"]
    hi_u = (min(t, T - h) if leak else t - h)
    if m in VOL:
        pool = np.sort(B["z"][m][h][B["u0"]:hi_u + 1])
        p = D.y[t] if m == "N0" else B["pts"][m][h][t]
        s = B["sig"][t] * math.sqrt(h)
        return p + s * q_floor(pool, 0.10), p + s * q_floor(pool, 0.90), p
    if m == "N3":
        pool = np.sort(B["ret"][h][B["u0"]:hi_u + 1]); p = D.y[t]
        return p + q_floor(pool, 0.10), p + q_floor(pool, 0.90), p
    if m == "N1":
        pool = np.sort(B["err1"][h][max(B["u0"], B["uv"]):hi_u + 1]); p = B["pts"]["N1"][h][t]
        return p - q_floor(pool, 0.90), p - q_floor(pool, 0.10), p      # err = f - y  =>  y = f - err
    if m == "N2":   # fixed band: the 90-day multipliers; below 90 d each multiplier ** sqrt(s/90)
        assert h <= 90, h
        q = FIXED_Q90; lo, md, hi = 10 ** (-q[2]), 10 ** (-q[1]), 10 ** (-q[0])
        if h < 90:
            f = math.sqrt(h / 90); lo, md, hi = lo ** f, md ** f, hi ** f
        p = B["pts"]["N4"][h][t]
        return p + math.log10(lo), p + math.log10(hi), p
    if m == "N2-WF":   # ADDENDUM: ENSEMBLE point; band = q10/q90 of ENSEMBLE's own h-day errors, u+h <= t, pool from 2014-01-06
        pool = np.sort(B["errE"][h][max(B["u0"], B["uv"]):hi_u + 1]); p = B["pts"]["N4"][h][t]
        return p - q_floor(pool, 0.90), p - q_floor(pool, 0.10), p
    if m == "N0-P16":  # ADDENDUM (sensitivity): N0 with the z pool from 2016-07-10; undefined (None) while that pool is empty
        pool = np.sort(B["z"]["N0"][h][B["p16"]:hi_u + 1])
        if len(pool) == 0: return None
        p = D.y[t]; s = B["sig"][t] * math.sqrt(h)
        return p + s * q_floor(pool, 0.10), p + s * q_floor(pool, 0.90), p
    raise ValueError(m)


# ---------------------------------------------------------------- scoring
def winkler(L, U, y): return (U - L) + (2 / ALPHA) * (max(L - y, 0.0) + max(y - U, 0.0))
def pinball(q, y, tau): d = y - q; return tau * d if d >= 0 else (tau - 1) * d


def score_rows(rows, m):
    """rows: list of (t, L, U, point, y). Returns per-origin Winkler scores + summary dict."""
    sc = []; cov = []; wid = []; pb = []; miss = []
    for t, L, U, p, y in rows:
        sc.append(winkler(L, U, y)); cov.append(L <= y <= U); wid.append(U - L)
        q50 = p if m in ("N1", "N2") else (L + U) / 2
        pb.append((pinball(L, y, 0.10) + pinball(q50, y, 0.50) + pinball(U, y, 0.90)) / 3)
        miss.append(abs(p - y))
    if not rows: return np.array([]), {"n": 0}
    return np.array(sc), {"n": len(rows), "mean_score": float(np.mean(sc)), "coverage": float(np.mean(cov)),
                          "median_width": float(10 ** np.median(wid)), "mean_pinball": float(np.mean(pb)),
                          "point_median_miss": float(10 ** np.median(miss))}


def boot_idx(n, b):
    rng = np.random.default_rng(SEED)        # re-seeded per window x horizon: every comparison there shares the same draws
    nb = -(-n // b)
    starts = rng.integers(0, n - b + 1, size=(DRAWS, nb))
    return (starts[:, :, None] + np.arange(b)[None, None, :]).reshape(DRAWS, -1)[:, :n]


def ci(d, idx):
    means = d[idx].mean(axis=1)
    return {"mean": float(d.mean()), "lo": float(np.percentile(means, 5)), "hi": float(np.percentile(means, 95))}


def load_truncated(cut):
    rows = json.load(open(DATAF))["data"]
    keep = [r for r in rows if r["time"][:10] <= cut.isoformat()]
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, f"trunc-{cut}.json"); json.dump({"data": keep}, open(p, "w"))
        return core.Data(p)


# ================================================================ main run
D = core.Data(DATAF); B = build(D); T = B["T"]
print(f"built full data: {D.day0} .. {D.day1} (T={T}), pool from {D.days[B['u0']]}, N1 pool from {D.days[B['uv']]}, {time.time() - T_START:.1f}s")
assert D.days[B["uv"]] == dt.date(2014, 1, 6), D.days[B["uv"]]   # N1 / N2-WF pool start named in the ADDENDUM
T0 = D.idx(GRID0)
GRID = list(range(T0, T, 7))
ORIG = {h: [t for t in GRID if t + h <= T] for h in HS}
LIVE = {h: [t for t in range(D.idx(LIVE0), T + 1) if t + h <= T] for h in HS}

IV = {}   # (m, h, t) -> (L, U, p)
for h in HS:
    for t in ORIG[h] + LIVE[h] + [T]:
        for m in MODELS + ADD:
            IV[(m, h, t)] = interval(B, m, h, t)
for h in HS:
    for t in ORIG[h]:
        assert all(IV[(m, h, t)][2] is not None for m in MODELS), ("missing point", m, h, t)


def rows_for(m, h, ts): return [(t,) + IV[(m, h, t)] + (D.y[t + h],) for t in ts if IV[(m, h, t)] is not None]   # None only for N0-P16


TABLE = {}; SC = {}
win_sets = {}
for wname, wd in WINDOWS:
    for h in HS: win_sets[(wname, h)] = [t for t in ORIG[h] if t >= D.idx(wd)]
for h in HS: win_sets[("LIVE", h)] = LIVE[h]
for (wname, h), ts in win_sets.items():
    for m in MODELS + ADD:
        s, summ = score_rows(rows_for(m, h, ts), m)
        TABLE.setdefault(wname, {}).setdefault(h, {})[m] = summ; SC[(wname, h, m)] = s

# ---------------- bootstrap CIs (weekly windows only)
CI = {}
for wname, _ in WINDOWS:
    for h in HS:
        n = len(win_sets[(wname, h)]); idx = boot_idx(n, BLOCK[h]); CI.setdefault(wname, {})[h] = {}
        for a in MODELS:
            for b in MODELS:
                if a != b: CI[wname][h][f"{a}-{b}"] = ci(SC[(wname, h, a)] - SC[(wname, h, b)], idx)

# ---------------- decision rule 1: shipped model per horizon
SHIP = {}; RULE1 = {}
for h in HS:
    base = TABLE["W16"][h]["N0"]["mean_score"]; qual = []
    for c in CHALLENGERS:
        d = CI["W16"][h][f"N0-{c}"]
        ok = TABLE["W16"][h][c]["mean_score"] < base and d["lo"] > 0
        RULE1.setdefault(h, {})[c] = {"diff_N0_minus": d, "qualifies": ok}
        if ok: qual.append(c)
    if not qual: ship = "N0"
    elif len(qual) == 1: ship = qual[0]
    else:   # lowest mean wins only if it beats the others with a CI excluding 0; else the simplest of the tied set
        best = min(qual, key=lambda c: TABLE["W16"][h][c]["mean_score"])
        tied = [c for c in qual if c == best or not (CI["W16"][h][f"{c}-{best}"]["lo"] > 0)]
        ship = min(tied, key=SIMPLICITY.index)
    SHIP[h] = ship

# ---------------- rules 2-4
RULE2 = {h: {"model": SHIP[h], "coverage": TABLE["W16"][h][SHIP[h]]["coverage"],
             "calibrated": 0.75 <= TABLE["W16"][h][SHIP[h]]["coverage"] <= 0.85} for h in HS}
RULE3 = {}
for h in HS:
    for other in ("N1", "N2"):
        d = CI["W16"][h][f"{SHIP[h]}-{other}"]
        RULE3.setdefault(h, {})[other] = {"diff": d, "beats": TABLE["W16"][h][SHIP[h]]["mean_score"] < TABLE["W16"][h][other]["mean_score"] and d["hi"] < 0}


def trailing_high(t): return max(D.P[max(0, t - 364):t + 1])


def splits(m, h):
    grp = {"drawdown: price >= 0.8 x 365d high": [], "drawdown: price < 0.8 x 365d high": [],
           "MVRV < 1": [], "MVRV >= 1": [], "MVRV missing": []}
    def hb(t):
        L, U, p = IV[(m, h, t)]; y = D.y[t + h]
        return (L <= y <= U, y < L)                               # (covered, missed below)
    for t in ORIG[h]:
        grp["drawdown: price >= 0.8 x 365d high" if D.P[t] >= 0.8 * trailing_high(t) else "drawdown: price < 0.8 x 365d high"].append(hb(t))
        mv = D.mvrv[t]
        grp["MVRV missing" if mv is None else ("MVRV < 1" if mv < 1 else "MVRV >= 1")].append(hb(t))
    grp["LIVE (daily origins from 2026-10-01)"] = [hb(t) for t in LIVE[h]]
    return {k: {"n": len(v), "coverage": (sum(c for c, _ in v) / len(v) if v else None),
                "missed_below": sum(b for _, b in v), "missed_above": sum((not c) and (not b) for c, b in v)} for k, v in grp.items()}


SPLITS = {h: splits(SHIP[h], h) for h in HS}

# ---------------- ADDENDUM (post-hoc): N2-WF / N0-P16 CIs and the N2-WF replacement rule
CIA = {}
for wname, _ in WINDOWS:
    for h in HS:
        ts = win_sets[(wname, h)]; idx = boot_idx(len(ts), BLOCK[h]); CIA.setdefault(wname, {})[h] = {}
        for o in MODELS: CIA[wname][h][f"N2-WF-{o}"] = ci(SC[(wname, h, "N2-WF")] - SC[(wname, h, o)], idx)
        sub = [i for i, t in enumerate(ts) if IV[("N0-P16", h, t)] is not None]      # N0-P16 paired on its defined origins
        idx2 = boot_idx(len(sub), BLOCK[h])
        for o in sorted({"N0", SHIP[h]}, key=MODELS.index):
            CIA[wname][h][f"N0-P16-{o}"] = ci(SC[(wname, h, "N0-P16")] - SC[(wname, h, o)][sub], idx2)
        CIA[wname][h]["N0-P16 dropped origins"] = len(ts) - len(sub)
FINAL = {}; ARULE = {}
for h in HS:
    sh = SHIP[h]; d = CIA["W16"][h][f"N2-WF-{sh}"]; cv = TABLE["W16"][h]["N2-WF"]["coverage"]
    lower = TABLE["W16"][h]["N2-WF"]["mean_score"] < TABLE["W16"][h][sh]["mean_score"]
    ok = lower and d["hi"] < 0 and 0.75 <= cv <= 0.85
    ARULE[h] = {"vs": sh, "diff_N2WF_minus_shipped": d, "lower_mean": lower, "ci_entirely_below_0": d["hi"] < 0, "coverage": cv,
                "coverage_in_75_85": 0.75 <= cv <= 0.85, "replaces": ok}
    FINAL[h] = "N2-WF" if ok else sh
SPLITS_F = {h: splits(FINAL[h], h) for h in HS if FINAL[h] != SHIP[h]}
print(f"scored + bootstrapped, {time.time() - T_START:.1f}s")

# ================================================================ controls
CTRL = {}
# (1) N1 reproduces the stored cycle_repeat 90 d errors (stored file made on the 2026-11-07 data; origin index -> date -> new index)
HAVE_STORED = os.path.exists(STORED) and os.path.exists(OLDF)   # private stored errors + the data they were made on
if HAVE_STORED: O = core.Data(OLDF); E = json.load(open(STORED))


def stored_diff(key, mine_fn):
    if not HAVE_STORED: return (float("nan"), 0)
    diffs = []
    for t_old, e_old in E[key]["90"]:
        t = D.idx(O.days[t_old]); diffs.append(abs(mine_fn(t) - e_old))
    return max(diffs), len(diffs)


CTRL["n1_stored"] = stored_diff("cycle_repeat", lambda t: B["pts"]["N1"][90][t] - D.y[t + 90])
CTRL["n1_stored_failing_variant"] = stored_diff("cycle_repeat", lambda t: B["shift1"][90][t] - D.y[t + 90])
CTRL["n4_stored_ensemble"] = stored_diff("ENSEMBLE", lambda t: B["pts"]["N4"][90][t] - D.y[t + 90])
CTRL["n6_stored_revert"] = stored_diff("revert", lambda t: B["pts"]["N6"][90][t] - D.y[t + 90])
# fast trend pull vs core.f_revert, sampled origins (one every ~300 days + every cut + today)
samp = sorted(set(list(range(B["u0"], T + 1, 300)) + [D.idx(c) for c in CUTS] + [T]))
pd = 0.0
for t in samp:
    fr = core.f_revert(D, t, HS_ORIG)
    for h in HS_ORIG: pd = max(pd, abs(fr(h) - B["pts"]["N6"][h][t]))
CTRL["pull_vs_core"] = (pd, len(samp) * len(HS_ORIG))
pd1 = 0.0
for t in samp: pd1 = max(pd1, abs(core.f_revert(D, t, [1])(1) - B["pts"]["N6"][1][t]))
CTRL["pull_vs_core_1d"] = (pd1, len(samp))
print(f"stored-error controls done, {time.time() - T_START:.1f}s")

# (2) look-ahead: intervals from truncated data equal full-data intervals; injected leak must break it
nc = 0; mx = 0.0; leak_mx = 0.0; leak_nc = 0; per_cut = {}
A_CELLS = [(m, h) for m in ADD for h in HS] + [(m, 1) for m in MODELS]   # every (model, horizon) cell new in the addenda
anc = 0; amx = 0.0; aleak_mx = 0.0; aleak_nc = 0; a_undef = 0; a_per_cut = {}
for c in CUTS:
    Dc = load_truncated(c); Bc = build(Dc); tc = Dc.idx(c)
    assert Dc.day1 == c and tc == D.idx(c), ("truncation wrong", Dc.day1, c)
    cmx = 0.0; cnc = 0
    for t in range(T0, tc + 1, 7):
        for h in HS_ORIG:
            for m in MODELS:
                full = IV.get((m, h, t)) or interval(B, m, h, t)
                tr = interval(Bc, m, h, t)
                for j in (0, 1):
                    dlt = abs(full[j] - tr[j]); cmx = max(cmx, dlt); cnc += 1
                lf = interval(B, m, h, t, leak=True); lt = interval(Bc, m, h, t, leak=True)
                for j in (0, 1):
                    leak_mx = max(leak_mx, abs(lf[j] - lt[j])); leak_nc += 1
    per_cut[str(c)] = {"comparisons": cnc, "max_diff": cmx}
    nc += cnc; mx = max(mx, cmx)
    amc = 0.0; acn = 0
    for t in range(T0, tc + 1, 7):
        for m, h in A_CELLS:
            full = IV.get((m, h, t)) or interval(B, m, h, t); tr = interval(Bc, m, h, t)
            if full is None or tr is None:                       # N0-P16 before its pool has members: must be undefined in BOTH
                if (full is None) != (tr is None): amc = float("inf")
                a_undef += 1; continue
            for j in (0, 1):
                amc = max(amc, abs(full[j] - tr[j])); acn += 1
            lf = interval(B, m, h, t, leak=True); lt = interval(Bc, m, h, t, leak=True)
            if lf is not None and lt is not None:
                for j in (0, 1):
                    aleak_mx = max(aleak_mx, abs(lf[j] - lt[j])); aleak_nc += 1
    a_per_cut[str(c)] = {"comparisons": acn, "max_diff": amc}
    anc += acn; amx = max(amx, amc)
    print(f"  truncation {c}: {cnc} comparisons, max diff {cmx} · addendum cells {acn}, max diff {amc}, {time.time() - T_START:.1f}s")
CTRL["lookahead"] = {"comparisons": nc, "max_diff": mx, "leak_comparisons": leak_nc, "leak_max_diff": leak_mx, "per_cut": per_cut}
CTRL["lookahead_addenda"] = {"cells": [f"{m}@{h}d" for m, h in A_CELLS], "comparisons": anc, "max_diff": amx, "leak_comparisons": aleak_nc,
                             "leak_max_diff": aleak_mx, "undefined_in_both": a_undef, "per_cut": a_per_cut}

# (3) scorer: L and U swapped must score worse, same origins
def scorer_ctrl(m, h):
    good = []; bad = []
    for t in ORIG[h]:
        L, U, p = IV[(m, h, t)]; y = D.y[t + h]
        good.append(winkler(L, U, y)); bad.append(winkler(U, L, y))
    return {"model": m, "correct": float(np.mean(good)), "swapped": float(np.mean(bad)), "n": len(good)}


CTRL["scorer"] = {h: scorer_ctrl(SHIP[h], h) for h in HS_ORIG}
SCORER_A = [(h, scorer_ctrl(SHIP[1], 1)) for h in [1]] + [(h, scorer_ctrl(FINAL[h], h)) for h in HS if FINAL[h] != SHIP[h]]

# ================================================================ today's ranges + params for the live page
def today_row(m, h):
    L, U, p = IV[(m, h, T)]
    return {"model": m, "date": str(D.days[T] + dt.timedelta(h)), "low": 10 ** L, "high": 10 ** U, "point": 10 ** p}


def zq(m, h):
    if m in VOL: pool = np.sort(B["z"][m][h][B["u0"]:T - h + 1]); kind = "z = (y[u+h] - point[u]) / (sigma[u] sqrt(h))"
    elif m == "N3": pool = np.sort(B["ret"][h][B["u0"]:T - h + 1]); kind = "h-day log10 return (no vol scaling)"
    elif m == "N2-WF": pool = np.sort(B["errE"][h][B["uv"]:T - h + 1]); kind = "ENSEMBLE h-day error (forecast - actual, log10); band = point - q90 .. point - q10"
    else: raise ValueError(m)
    return {"model": m, "kind": kind, "n": int(len(pool)), "q10": q_floor(pool, 0.10), "q50": q_floor(pool, 0.50), "q90": q_floor(pool, 0.90)}


TODAY = {h: today_row(SHIP[h], h) for h in HS}            # frozen rule-1 model
TODAY_F = {h: today_row(FINAL[h], h) for h in HS}         # after the ADDENDUM's N2-WF rule
ZQ = {h: zq(SHIP[h], h) for h in HS}
ZQ_F = {h: zq(FINAL[h], h) for h in HS}
REPLACED = [h for h in HS if FINAL[h] != SHIP[h]]
PARAMS = {"prereg": "PREREG-nearterm-2026-12-20.md", "data_end": str(D.days[T]), "price_end": D.P[T],
          "shipped": {str(h): FINAL[h] for h in HS}, "lambda": LAM,
          "sigma_seed": "population variance (mean removed, /30) of the first 30 daily log10 returns from 2010-07-19; sigma2_t = lam*sigma2_{t-1} + (1-lam)*r_t^2 (r_t = return ON day t)",
          "z_quantiles": {str(h): ZQ_F[h] for h in HS}, "pool_start": str(POOL0), "percentile_rule": "index floor(p*(N-1)) on the sorted pool",
          "sigma_end": B["sig"][T],
          "ranges_end": {str(h): {k: (round(v) if isinstance(v, float) else v) for k, v in TODAY_F[h].items()} for h in HS}}
if REPLACED:   # ADDENDUM rule fired somewhere: N2-WF's error-quantile band per horizon from the full pool (u+h <= data end, from 2014-01-06)
    PARAMS["n2wf_error_quantiles"] = {str(h): zq("N2-WF", h) for h in HS}
    PARAMS["addendum_replaced"] = {str(h): f"{SHIP[h]} -> N2-WF" for h in REPLACED}
PARAMS["note_1d"] = "1-day entries added by ADDENDUM 2 (post-hoc, 2026-12-20)"

# ================================================================ write outputs
os.makedirs(OUT_DIR, exist_ok=True)
VER1 = (f"VERIFIED: N1 vs stored cycle_repeat 90d → max |diff| {CTRL['n1_stored'][0]:.3g} on {CTRL['n1_stored'][1]} shared origins" if HAVE_STORED
        else "SKIPPED: N1 vs stored cycle_repeat 90d (needs the private stored errors file data/errors-ensemble-backtest.json)")
lk = CTRL["lookahead"]
VER2 = (f"VERIFIED: look-ahead truncation → {lk['comparisons']} comparisons, max diff {lk['max_diff']:.3g}; injected leak → max diff {lk['leak_max_diff']:.3g} "
        + ("(check fails as required)" if lk["leak_max_diff"] > 0 else "(LEAK NOT DETECTED: control broken)"))
VER3 = "; ".join(f"VERIFIED: scorer control → swapped band mean score {CTRL['scorer'][h]['swapped']:.4f} {'>' if CTRL['scorer'][h]['swapped'] > CTRL['scorer'][h]['correct'] else '<='} correct {CTRL['scorer'][h]['correct']:.4f} ({h} d, {CTRL['scorer'][h]['model']}, n {CTRL['scorer'][h]['n']})" for h in HS_ORIG)
la = CTRL["lookahead_addenda"]
VER_A = (f"VERIFIED (addenda): look-ahead truncation over N2-WF and N0-P16 at 1/7/30/90 d and all six original models at 1 d → {la['comparisons']} comparisons, "
         f"max diff {la['max_diff']:.3g} ({la['undefined_in_both']} N0-P16 cells undefined in both); injected leak → max diff {la['leak_max_diff']:.3g} "
         + ("(check fails as required)" if la["leak_max_diff"] > 0 else "(LEAK NOT DETECTED: control broken)"))
VER_S = "; ".join(f"VERIFIED (addenda): scorer control → swapped band mean score {r['swapped']:.4f} {'>' if r['swapped'] > r['correct'] else '<='} correct {r['correct']:.4f} ({h} d, {r['model']}, n {r['n']})" for h, r in SCORER_A)
print(VER1); print(VER2); print(VER3); print(VER_A); print(VER_S)


def orig_rows(h, models): return {m: [[str(D.days[t]), round(IV[(m, h, t)][0], 6), round(IV[(m, h, t)][1], 6), round(IV[(m, h, t)][2], 6), round(D.y[t + h], 6)]
                                      for t in ORIG[h] + LIVE[h] if IV[(m, h, t)] is not None] for m in models}


res = {"prereg": "PREREG-nearterm-2026-12-20.md", "data": os.path.basename(DATAF), "data_end": str(D.days[T]), "price_end": D.P[T],
       "verified": [VER1, VER2, VER3], "tables": {w: {str(h): {m: d[h][m] for m in MODELS} for h in HS_ORIG} for w, d in TABLE.items()},
       "ci_90": {w: {str(h): d[h] for h in HS_ORIG} for w, d in CI.items()},
       "shipped": {str(h): SHIP[h] for h in HS_ORIG}, "rule1": {str(h): RULE1[h] for h in HS_ORIG}, "rule2": {str(h): RULE2[h] for h in HS_ORIG},
       "rule3": {str(h): RULE3[h] for h in HS_ORIG}, "rule4_splits": {str(h): SPLITS[h] for h in HS_ORIG},
       "controls": {"n1_stored": CTRL["n1_stored"], "n1_stored_failing_variant_window_start_plus_1d": CTRL["n1_stored_failing_variant"],
                    "n4_stored_ensemble_90d": CTRL["n4_stored_ensemble"], "n6_stored_revert_90d": CTRL["n6_stored_revert"],
                    "pull_prefix_vs_core_f_revert": CTRL["pull_vs_core"], "lookahead": CTRL["lookahead"], "scorer": {str(h): v for h, v in CTRL["scorer"].items()}},
       "today": {str(h): TODAY[h] for h in HS_ORIG},
       "origins": {str(h): orig_rows(h, MODELS) for h in HS_ORIG},
       "runtime_s": None,
       "addendum_posthoc": {"spec": "PREREG-nearterm-2026-12-20.md § ADDENDUM (written after the first results)",
                            "tables": {w: {str(h): {m: d[h][m] for m in ADD} for h in HS} for w, d in TABLE.items()},
                            "ci_90": {w: {str(h): d[h] for h in HS} for w, d in CIA.items()},
                            "n2wf_rule": {str(h): v for h, v in ARULE.items()}, "final_shipped": {str(h): FINAL[h] for h in HS},
                            "replaced": [str(h) for h in REPLACED], "splits_final_if_replaced": {str(h): v for h, v in SPLITS_F.items()},
                            "lookahead": la, "verified": [VER_A] + VER_S.split("; "), "today_final": {str(h): TODAY_F[h] for h in HS},
                            "origins": {str(h): orig_rows(h, ADD) for h in HS}},
       "addendum2_1d_posthoc": {"spec": "PREREG-nearterm-2026-12-20.md § ADDENDUM 2 (h = 1 day)",
                                "tables": {w: {m: d[1][m] for m in MODELS} for w, d in TABLE.items()}, "ci_90": {w: d[1] for w, d in CI.items()},
                                "shipped": SHIP[1], "rule1": RULE1[1], "rule2": RULE2[1], "rule3": RULE3[1], "rule4_splits": SPLITS[1],
                                "pull_prefix_vs_core_f_revert_1d": CTRL["pull_vs_core_1d"], "today": TODAY[1], "origins": orig_rows(1, MODELS)}}
res["runtime_s"] = round(time.time() - T_START, 1)
json.dump(res, open(OUT_JSON, "w"), indent=1)
json.dump(PARAMS, open(OUT_PARAMS, "w"), indent=1)


# ---------------- RESULTS markdown (every number below comes from the objects above, never retyped)
def x(v): return f"×{v:.3f}"
def pct(v): return "—" if v is None else f"{v:.1%}"
def fmt_ci(d): return f"{d['mean']:+.4f} [{d['lo']:+.4f}, {d['hi']:+.4f}]"


def table(wname, h, models=MODELS, ship=None, ref=False):
    ship = SHIP if ship is None else ship
    out = ["| model | n | mean score | coverage | median width | mean pinball | point median miss |", "|---|---|---|---|---|---|---|"]
    for m in models:
        s = TABLE[wname][h][m]
        if s["n"] == 0: out.append(f"| {m} {NAME[m]} | 0 | — | — | — | — | — |"); continue
        tag = (" (shipped, for reference)" if ref else " **(shipped)**") if m == ship[h] else ""
        out.append(f"| {m} {NAME[m]}{tag} | {s['n']} | {s['mean_score']:.4f} | {pct(s['coverage'])} | {x(s['median_width'])} | {s['mean_pinball']:.4f} | {x(s['point_median_miss'])} |")
    return out


L_ = [f"# RESULTS — near-term ranges (7 / 30 / 90 days) · run {dt.date.today()}",
      "",
      f"Spec: `PREREG-nearterm-2026-12-20.md` (frozen before any result; unchanged). Script: `test_nearterm.py`. Data: `data/{os.path.basename(DATAF)}`, last close {D.days[T]} ${D.P[T]:,.0f}. "
      f"Runtime {res['runtime_s']} s. Scores in log10; lower is better. Interval score = 80% Winkler, (U−L) + 10·[(L−y)⁺ + (y−U)⁺].",
      "",
      "## Controls (verbatim from the run)",
      "", f"- {VER1}", f"- {VER2}"] + [f"- {v}" for v in VER3.split("; ")] + [
      f"- N1 control can fail: with Cycle Repeat's window start moved one day later, max |diff| vs the stored errors = {CTRL['n1_stored_failing_variant'][0]:.3g} on {CTRL['n1_stored_failing_variant'][1]} origins." if HAVE_STORED else "- N1 stored-file control and its failing variant: SKIPPED (private stored file absent).",
      f"- Extra (not in PREREG): N4 point vs stored ENSEMBLE 90 d errors max |diff| {CTRL['n4_stored_ensemble'][0]:.3g} (n {CTRL['n4_stored_ensemble'][1]}); N6 point vs stored revert 90 d max |diff| {CTRL['n6_stored_revert'][0]:.3g} (n {CTRL['n6_stored_revert'][1]}); prefix-sum trend pull vs `core.f_revert` max |diff| {CTRL['pull_vs_core'][0]:.3g} on {CTRL['pull_vs_core'][1]} sampled origin×horizon pairs." if HAVE_STORED else "- N4 / N6 stored-file controls: SKIPPED (private stored file absent).",
      "- Look-ahead per cut: " + " · ".join(f"{c} {v['comparisons']} comparisons, max diff {v['max_diff']:.3g}" for c, v in lk["per_cut"].items()) + ". Comparisons = L and U of every model at every weekly grid origin ≤ the cut, all three horizons; the leak variant lets pool members u ≤ t (u+h > t).",
      "",
      "## Decision rules",
      ""]
for h in HS_ORIG:
    r1 = "; ".join(f"{c} mean {TABLE['W16'][h][c]['mean_score']:.4f}, N0−{c} {fmt_ci(RULE1[h][c]['diff_N0_minus'])} → {'qualifies' if RULE1[h][c]['qualifies'] else 'does not qualify'}" for c in CHALLENGERS)
    L_.append(f"- **Rule 1, {h} d → shipped {SHIP[h]} {NAME[SHIP[h]]}.** N0 mean {TABLE['W16'][h]['N0']['mean_score']:.4f}; {r1}.")
for h in HS_ORIG:
    r = RULE2[h]
    L_.append(f"- **Rule 2, {h} d:** {r['model']} W16 coverage {r['coverage']:.1%} → " + ("calibrated (within 75–85%)." if r["calibrated"] else f"not calibrated ({r['coverage']:.1%})."))
for h in HS_ORIG:
    a = RULE3[h]["N1"]; b = RULE3[h]["N2"]
    L_.append(f"- **Rule 3, {h} d:** {SHIP[h]} − N1 {fmt_ci(a['diff'])} → {'beats Cycle Repeat' if a['beats'] else 'does NOT beat Cycle Repeat (CI includes 0 or wrong sign)'}; "
              f"{SHIP[h]} − N2 {fmt_ci(b['diff'])} → {'beats the fixed band' if b['beats'] else 'does NOT beat the fixed band'}.")
for h in HS_ORIG:
    s = SPLITS[h]
    L_.append(f"- **Rule 4, {h} d ({SHIP[h]}):** " + " · ".join(f"{k} {pct(v['coverage'])} (n {v['n']}; missed below {v['missed_below']}, above {v['missed_above']})" for k, v in s.items() if v["n"] or k.startswith("LIVE")) + ".")
L_ += ["", "## Today's 80% ranges (shipped model, last close " + f"{D.days[T]} ${D.P[T]:,.0f})", "",
       "| horizon | date | model | low | high |", "|---|---|---|---|---|"]
for h in HS_ORIG:
    r = TODAY[h]; L_.append(f"| {h} d | {r['date']} | {r['model']} {NAME[r['model']]} | ${r['low']:,.0f} | ${r['high']:,.0f} |")
L_ += ["", f"σ (EWMA, log10/day) on {D.days[T]}: {B['sig'][T]:.5f}. Pool quantiles behind these ranges: " +
       " · ".join(f"{h} d {ZQ[h]['model']} q10 {ZQ[h]['q10']:+.3f} / q50 {ZQ[h]['q50']:+.3f} / q90 {ZQ[h]['q90']:+.3f} (n {ZQ[h]['n']})" for h in HS_ORIG) + ".", ""]
for wname in ["W16", "W19", "W22", "LIVE"]:
    L_ += [f"## {wname} " + {"W16": "(weekly origins from 2016-07-10)", "W19": "(weekly origins from 2019-01-06)", "W22": "(weekly origins from 2022-01-02)",
                             "LIVE": "(every daily origin from 2026-10-01 maturing by 2026-12-19; never selects)"}[wname], ""]
    for h in HS_ORIG:
        L_ += [f"**{h} days**", ""] + table(wname, h) + [""]
        if wname != "LIVE":
            sh = SHIP[h]
            L_.append(f"90% block-bootstrap CI of the mean-score difference ({wname}, {h} d; negative = first model better): " +
                      " · ".join(f"{sh}−{o} {fmt_ci(CI[wname][h][f'{sh}-{o}'])}" for o in MODELS if o != sh) +
                      ("" if sh == "N0" else " · " + " · ".join(f"N0−{c} {fmt_ci(CI[wname][h][f'N0-{c}'])}" for c in CHALLENGERS if c != sh)))
            L_.append("")
L_ += ["## Deviations / interpretations (chosen before seeing results)", "",
       f"1. **N1 error pool start.** The PREREG gives N1's pool as 'daily origins u ≤ t−h' with no start date. Before {D.days[B['uv']]} `core.f_bitbo` cannot look back 210,000 blocks inside the price data (it starts 2010-07-18), so it replays from the data start instead; those are not Cycle Repeat errors. N1's pool therefore uses daily origins from {D.days[B['uv']]} (the first genuine 210,000-block window). Every scored origin (from 2016-07-10) has a genuine window.",
       "2. **EWMA seed.** 'Variance of the first 30 daily returns' read as the population variance (mean removed, ÷30) of r_1..r_30 (2010-07-19..2010-08-17); σ²_t = λσ²_{t−1} + (1−λ)r_t², so σ_t includes the return on day t (data ≤ t). The seed's weight by 2011-01-01 is 0.94^137 ≈ 0.0002.",
       "3. **LIVE at 90 days is empty.** The first daily origin, 2026-10-01, matures 2026-12-30, after the data end 2026-12-19, so LIVE has n = 0 at 90 d (n "
       + f"{len(LIVE[7])} at 7 d, {len(LIVE[30])} at 30 d).",
       "4. **Trend pull by prefix sums.** `core.f_revert`'s Σe_i·e_{i+h} / Σe_i² is computed from sequential prefix sums of y·y, y·x, x·y, x·x (algebraically identical; needed for daily origins in the time budget). Floating-point gap to `core.f_revert` is reported under Controls.",
       "5. **N4 / N6 pools from 2011-01-01 (literal).** Before 2014-01-06 the echo half of the ENSEMBLE uses `core.f_replay`'s window clipped at the data start, and before 2016-07-09 its shrink k = 1 (fewer than two completed epochs). Kept as the PREREG specifies the pool from 2011-01-01.",
       "6. **Mean pinball** = the average of the three pinball losses (q10 = L, q50, q90 = U) per origin, then the mean over origins.",
       f"7. **Bootstrap.** Non-circular moving blocks: ⌈n/b⌉ block starts drawn uniformly from 0..n−b, concatenated, truncated to n; `numpy.random.default_rng({SEED})` re-seeded for each window × horizon so every comparison in that cell uses the same draws; CI = 5th–95th percentile of the {DRAWS} resampled mean differences ('90% CI'). Rule 3 uses the same 90% CI.",
       "8. **Rule 1 with two qualifying challengers** (not triggered unless shown above): the lowest mean wins only if it beats the other with a CI excluding 0; otherwise the simplest (N3 < N6 < N4).",
       "9. **Trailing 365-day high** = the highest daily close in the 365 days ending on the origin (inclusive).",
       "10. **N2's band is a fixed full-sample band** (the 90-day error percentiles of an earlier full-history backtest, FIXED_Q90), so it passes the look-ahead check trivially (the band does not read the data at all; only its ENSEMBLE point does) while still being flattered, as the PREREG says.",
       "11. **params-nearterm.json** carries the PREREG's keys plus `sigma_end`, `ranges_end`, `sigma_seed`, `pool_start` and `percentile_rule`, so the live page can reproduce today's ranges.",
       ""]

# ---------------- ADDENDUM (post-hoc) section: N2-WF and N0-P16 at 7 / 30 / 90 d
A_ = ["## ADDENDUM (post-hoc)", "",
      "Spec: `PREREG-nearterm-2026-12-20.md` § ADDENDUM, written 2026-12-20 AFTER the results above. **N2-WF** = ENSEMBLE point with a walk-forward band "
      "(q10/q90 of ENSEMBLE's own h-day errors, daily origins u from 2014-01-06 with u+h ≤ t). **N0-P16** = N0 with its z pool starting 2016-07-10 "
      "(sensitivity only, never selects). Selection: frozen rule 1 stands; N2-WF replaces the shipped model at a horizon only if its W16 mean score is "
      "lower with the 90% CI excluding 0 AND its W16 coverage is 75–85%. Nothing above this section changed (same script, same pass; the original "
      "outputs are built from the original six models and three horizons only).", "",
      f"- {VER_A}"] + [f"- {v}" for v in VER_S.split("; ")] + [
      "- Look-ahead per cut (addendum cells): " + " · ".join(f"{c} {v['comparisons']} comparisons, max diff {v['max_diff']:.3g}" for c, v in la["per_cut"].items()) + ".", "",
      "### Selection verdict (ADDENDUM rule)", ""]
for h in HS:
    a = ARULE[h]
    A_.append(f"- **{h} d:** N2-WF − {a['vs']} {fmt_ci(a['diff_N2WF_minus_shipped'])} (W16); N2-WF W16 coverage {a['coverage']:.1%} → "
              + (f"**N2-WF replaces {a['vs']}**." if a["replaces"] else
                 f"{a['vs']} stays (" + ", ".join(w for w, ok in (("mean not lower", not a["lower_mean"]), ("90% CI not entirely below 0", not a["ci_entirely_below_0"]),
                                                                    ("coverage outside 75–85%", not a["coverage_in_75_85"])) if ok) + ")."))
A_.append("")
A_.append("**params-nearterm.json:** " + ("N2-WF replaces the shipped model at " + ", ".join(f"{h} d" for h in REPLACED)
                                          + "; `shipped`, `z_quantiles` (now N2-WF's error quantiles for that horizon), `ranges_end` updated and `n2wf_error_quantiles` added for every horizon."
                                          if REPLACED else "no N2-WF replacement at any horizon, so the 7/30/90-day entries are unchanged (ADDENDUM 2 adds the 1-day entries)."))
A_.append("")
if REPLACED:
    A_ += ["Today's 80% ranges after the ADDENDUM rule:", "", "| horizon | date | model | low | high |", "|---|---|---|---|---|"]
    for h in HS:
        r = TODAY_F[h]; A_.append(f"| {h} d | {r['date']} | {r['model']} {NAME[r['model']]} | ${r['low']:,.0f} | ${r['high']:,.0f} |")
    A_ += [""]
    for h, sp in SPLITS_F.items():
        A_.append(f"- Coverage split, {h} d (N2-WF): " + " · ".join(f"{k} {pct(v['coverage'])} (n {v['n']}; missed below {v['missed_below']}, above {v['missed_above']})" for k, v in sp.items() if v["n"] or k.startswith("LIVE")) + ".")
    A_.append("")
for wname in ["W16", "W19", "W22", "LIVE"]:
    A_ += [f"### {wname} (ADDENDUM models; shipped row repeated for reference)", ""]
    for h in HS_ORIG:
        A_ += [f"**{h} days**", ""] + table(wname, h, [SHIP[h]] + ADD, ref=True) + [""]
        if wname != "LIVE":
            c = CIA[wname][h]; sh = SHIP[h]
            A_.append(f"90% CI ({wname}, {h} d): N2-WF−{sh} {fmt_ci(c[f'N2-WF-{sh}'])}" + ("" if sh == "N2" else f" · N2-WF−N2 {fmt_ci(c['N2-WF-N2'])}")
                      + " · " + " · ".join(f"N0-P16−{o} {fmt_ci(c[f'N0-P16-{o}'])}" for o in sorted({'N0', sh}, key=MODELS.index))
                      + (f" (N0-P16 paired on its defined origins; {c['N0-P16 dropped origins']} early origin(s) dropped because its pool was still empty)" if c["N0-P16 dropped origins"] else ""))
            A_.append("")
A_ += ["### ADDENDUM deviations / interpretations", "",
       "1. **N0-P16 before its pool exists.** At origins where no z_u with u ≥ 2016-07-10 and u+h ≤ t exists yet, N0-P16 has no interval; those W16 origins are dropped "
       "from its rows and its CIs are paired with the other model on its defined origins only. Its first defined origins use pools of only a few members (literal reading; it never selects).",
       "2. **N2-WF pool start** = 2014-01-06, the same first genuine 210,000-block window as N1 (asserted in the script).",
       "3. **Same bootstrap draws.** N2-WF comparisons use the same per-window × horizon draws as the original CIs (same n, same seed).", ""]

# ---------------- ADDENDUM 2 (post-hoc) section: h = 1 day, every model
h = 1
B_ = ["## ADDENDUM 2 (post-hoc) — 1 day", "",
      "Spec: `PREREG-nearterm-2026-12-20.md` § ADDENDUM 2 (horizon added later): h = 1 for every model, same weekly origins, windows, LIVE, scores and decision rules, "
      "bootstrap block 13 weeks; N2 at 1 day = the 90-day band × sqrt(1/90). Rules 1–4 and the ADDENDUM's N2-WF rule applied as above.", "",
      f"- Prefix-sum trend pull vs `core.f_revert` at 1 d: max |diff| {CTRL['pull_vs_core_1d'][0]:.3g} on {CTRL['pull_vs_core_1d'][1]} sampled origins.",
      f"- Look-ahead and scorer controls for 1 d: in the ADDENDUM's VERIFIED lines above (all eight models at 1 d are inside the addendum look-ahead cells).", "",
      "### Decision rules, 1 day", ""]
r1 = "; ".join(f"{c} mean {TABLE['W16'][h][c]['mean_score']:.4f}, N0−{c} {fmt_ci(RULE1[h][c]['diff_N0_minus'])} → {'qualifies' if RULE1[h][c]['qualifies'] else 'does not qualify'}" for c in CHALLENGERS)
B_.append(f"- **Rule 1 → shipped {SHIP[h]} {NAME[SHIP[h]]}.** N0 mean {TABLE['W16'][h]['N0']['mean_score']:.4f}; {r1}.")
r = RULE2[h]; B_.append(f"- **Rule 2:** {r['model']} W16 coverage {r['coverage']:.1%} → " + ("calibrated (within 75–85%)." if r["calibrated"] else f"not calibrated ({r['coverage']:.1%})."))
a = RULE3[h]["N1"]; b = RULE3[h]["N2"]
B_.append(f"- **Rule 3:** {SHIP[h]} − N1 {fmt_ci(a['diff'])} → {'beats Cycle Repeat' if a['beats'] else 'does NOT beat Cycle Repeat (CI includes 0 or wrong sign)'}; "
          f"{SHIP[h]} − N2 {fmt_ci(b['diff'])} → {'beats the fixed band' if b['beats'] else 'does NOT beat the fixed band'}.")
B_.append(f"- **Rule 4 ({SHIP[h]}):** " + " · ".join(f"{k} {pct(v['coverage'])} (n {v['n']}; missed below {v['missed_below']}, above {v['missed_above']})" for k, v in SPLITS[h].items() if v["n"] or k.startswith("LIVE")) + ".")
B_.append(f"- **ADDENDUM rule:** see the 1 d line in the ADDENDUM verdict above → final 1-day model {FINAL[h]} {NAME[FINAL[h]]}.")
rt = TODAY_F[h]
B_ += ["", f"**Today's 1-day 80% range** ({rt['model']} {NAME[rt['model']]}, from the last close {D.days[T]} ${D.P[T]:,.0f}, for {rt['date']}): "
       f"${rt['low']:,.0f} – ${rt['high']:,.0f} (point ${rt['point']:,.0f}; pool q10 {ZQ_F[h]['q10']:+.3f} / q90 {ZQ_F[h]['q90']:+.3f}, n {ZQ_F[h]['n']}).", ""]
for wname in ["W16", "W19", "W22", "LIVE"]:
    B_ += [f"### {wname}, 1 day", ""] + table(wname, h, MODELS + ADD) + [""]
    if wname != "LIVE":
        sh = SHIP[h]; c = CIA[wname][h]
        B_.append(f"90% CI ({wname}, 1 d; negative = first model better): " + " · ".join(f"{sh}−{o} {fmt_ci(CI[wname][h][f'{sh}-{o}'])}" for o in MODELS if o != sh)
                  + ("" if sh == "N0" else " · " + " · ".join(f"N0−{cc} {fmt_ci(CI[wname][h][f'N0-{cc}'])}" for cc in CHALLENGERS if cc != sh))
                  + f" · N2-WF−{sh} {fmt_ci(c[f'N2-WF-{sh}'])} · N2-WF−N2 {fmt_ci(c['N2-WF-N2'])} · "
                  + " · ".join(f"N0-P16−{o} {fmt_ci(c[f'N0-P16-{o}'])}" for o in sorted({'N0', sh}, key=MODELS.index)))
        B_.append("")
B_ += [f"1-day LIVE has n = {len(LIVE[1])} daily origins (2026-10-01 .. {D.days[LIVE[1][-1]]}).", ""]
open(OUT_MD, "w").write("\n".join(L_ + A_ + B_) + "\n")
print(f"wrote {OUT_MD}\nwrote {OUT_JSON}\nwrote {OUT_PARAMS}\nshipped (rule 1) {SHIP} · final after ADDENDUM {FINAL} · total {time.time() - T_START:.1f}s")
