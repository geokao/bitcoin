"""Per-horizon forecaster test (2026-12-20) — spec frozen in PREREG-horizons-2026-12-20.md, followed as written (literal reading on
any ambiguity, each one listed under Deviations in RESULTS-horizons-2026-12-20.md). Every fit, rho_h pair, damping ratio and block
height uses data <= origin only. Errors log10, forecast - actual.
Run: python3 test_horizons.py   -> main run + controls; writes data/RESULTS-horizons-2026-12-20.md, data/horizons/results.json,
                                   data/params-horizons.json. Modifies no other file.
Needs data/coinmetrics-btc-2026-12-19.json (python3 get_data.py --end 2026-12-19). The spec is
PREREG-horizons-2026-12-20.md beside this file (people's names, AI tool names and private file references removed).
Controls against private stored files print SKIPPED when those files are absent; the look-ahead and
leak controls always run."""
import sys, os, json, math, time, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import core
import test_planc_trend as PT   # T2 / rule "144" functions (fit, forecasts, g_fut, get, truncated). Has a __main__ guard: import runs defs only.

MAIN = os.path.join(HERE, "data/coinmetrics-btc-2026-12-19.json")
F1107 = os.path.join(HERE, "data/coinmetrics-btc-2026-11-07.json")
F1123 = os.path.join(HERE, "data/coinmetrics-btc-2026-11-23.json")
ENS_STORED = os.path.join(HERE, "data/errors-ensemble-backtest.json")
T2_STORED = os.path.join(HERE, "data/planc-trend/walkforward-2026-11-23.json")
OUTD = os.path.join(HERE, "data/horizons")
RES_JSON = os.path.join(OUTD, "results.json")
PARAMS = os.path.join(HERE, "data/params-horizons.json")
RESULTS_MD = os.path.join(HERE, "data", "RESULTS-horizons-2026-12-20.md")
LOGF = os.path.join(HERE, "data/forecast-log.jsonl")
HAVE_CE = os.path.exists(ENS_STORED) and os.path.exists(F1107)   # private stored errors + the data they were made on
HAVE_CB = os.path.exists(T2_STORED) and os.path.exists(F1123)

HZ = [180, 365, 730, 1095, 1826, 2557, 3652]
MODELS = ["NAIVE", "CYCLE REPEAT", "C-LINE", "C-PULL", "C-ENS", "C-K75", "B-LINE", "B-PULL", "B-ENS"]
# simplicity order (PREREG): NAIVE < LINE < K75 < PULL < ENS, calendar = block. CYCLE REPEAT is not in the PREREG order:
# literal reading = it gets no simplicity preference, ranked after ENS (logged under Deviations).
RANK = {"NAIVE": 0, "C-LINE": 1, "B-LINE": 1, "C-K75": 2, "C-PULL": 3, "B-PULL": 3, "C-ENS": 4, "B-ENS": 4, "CYCLE REPEAT": 5}
TIE = 0.004
MIN_PAIRS = 365
K75 = 0.75
MIN_WIN = 52
DRAWS, SEED = 2000, 20261220
LA_DATES = ["2013-06-30", "2016-07-10", "2018-12-16", "2020-05-10", "2022-06-19"]
WSTART = {"W13": dt.date(2013, 1, 6), "W16": dt.date(2016, 7, 10), "W19": dt.date(2019, 1, 6), "W22": dt.date(2022, 1, 2)}
WORDER = ["W16", "W19", "W22", "W13"]
PRIMARY = {h: ("W13" if h >= 2557 else "W16") for h in HZ}
PREVIOUS = {h: ("C-ENS" if h <= 730 else "C-LINE") for h in HZ}   # the previous default: C-ENS <= 2 y, C-LINE >= 3 y
LABEL = {180: "6 months", 365: "1 year", 730: "2 years", 1095: "3 years", 1826: "5 years", 2557: "7 years", 3652: "10 years"}
DESC = {"NAIVE": "today's price", "CYCLE REPEAT": "core.f_bitbo (replay of the last 210,000 blocks)",
        "C-LINE": "calendar power-law trend at t+h (core.f_trend)", "C-PULL": "core.f_revert (trend + residual x rho_h)",
        "C-ENS": "mean of C-PULL and damped echo core.f_replay",
        "C-K75": "10^(T_t + 0.75 (T_t+h - T_t)), T = calendar trend (cautious line)",
        "B-LINE": "OLS log10 price on log10 block height, height_t + 144 h (test_planc_trend T2 rule 144)",
        "B-PULL": "B-LINE + residual x rho_h (test_planc_trend.forecasts T2 144)",
        "B-ENS": "mean of B-PULL and its damped echo (test_planc_trend.forecasts T2 144)"}


def anniv(d, y):   # calendar anniversary (29 Feb -> 28 Feb)
    try: return d.replace(year=d.year + y)
    except ValueError: return d.replace(year=d.year + y, day=28)


# walk-forward coverage, copied verbatim from an earlier chart script
def wf_cover(es, h):
    hit = tot = 0
    for t_, e_ in es:
        past_ = sorted(v for tt, v in es if tt + h <= t_)
        if len(past_) < 30: continue
        tot += 1; hit += past_[int(0.10 * (len(past_) - 1))] <= e_ <= past_[int(0.90 * (len(past_) - 1))]
    return hit, tot


class LeakD:
    """INJECTED LEAK, look-ahead control only: every calendar trend fit uses ALL data (the fit at the file's last index)."""
    def __init__(self, D): self._D = D
    def __getattr__(self, k): return getattr(self._D, k)
    def fit(self, t): return self._D.fit(len(self._D.days) - 1)


def forecasts_at(A, t, hz, leak=False):
    """{model: {h: log10 forecast or None}} from origin t; data <= t only unless leak=True. C-ECHO/B-ECHO = diagnostics, not menu."""
    D = A.D; Dc = LeakD(D) if leak else D
    out = {m: {} for m in MODELS + ["C-ECHO", "B-ECHO"]}
    nv = core.f_naive(D, t); cr = core.f_bitbo(D, t)
    tr = core.f_trend(Dc, t); rv = core.f_revert(Dc, t, hz); ec = core.f_replay(Dc, t, damp=True)
    a, n = Dc.fit(t); Tt = core.trend_at(D, a, n, t, 0)
    p = PT.fit(A, "T2", A.last if leak else t)
    okh = [h for h in hz if t + 1 - h >= MIN_PAIRS]          # pull needs >= 365 residual pairs at lag h (pairs = t+1-h)
    fb = PT.forecasts(A, "T2", p, t, okh, "144") if okh else {}
    for h in hz:
        out["NAIVE"][h] = nv(h)
        out["CYCLE REPEAT"][h] = cr(h)
        Th = tr(h); out["C-LINE"][h] = Th
        pu = rv(h) if t + 1 - h >= MIN_PAIRS else None; out["C-PULL"][h] = pu
        e = ec(h); out["C-ECHO"][h] = e
        out["C-ENS"][h] = (pu + e) / 2 if (pu is not None and e is not None) else None
        out["C-K75"][h] = Tt + K75 * (Th - Tt)
        out["B-LINE"][h] = PT.g_fut(A, "T2", p, t, h, "144")
        bp, be = fb.get(h, (None, None)); out["B-PULL"][h] = bp; out["B-ECHO"][h] = be
        out["B-ENS"][h] = (bp + be) / 2 if (bp is not None and be is not None) else None
    return out


def boot_ci(ae_w, ae_p, h):
    """Moving-block bootstrap 90% CI of median|err_w| - median|err_p| (log10); block = ceil(h/7) weekly origins, 2,000 draws,
    seed 20261220 (same algorithm as test_planc_trend.stats, fresh rng per call)."""
    n = len(ae_w); step = math.ceil(h / 7); Lb = min(step, n); nb = math.ceil(n / Lb)
    rng = np.random.default_rng(SEED)
    starts = rng.integers(0, n - Lb + 1, size=(DRAWS, nb))
    ix = (starts[:, :, None] + np.arange(Lb)[None, None, :]).reshape(DRAWS, -1)[:, :n]
    d = np.median(ae_w[ix], axis=1) - np.median(ae_p[ix], axis=1)
    return [float(np.percentile(d, 5)), float(np.percentile(d, 95))], round(n / Lb, 2), n - Lb + 1


def q_low(xs, q): xs = sorted(xs); return xs[int(q * (len(xs) - 1))]   # nearest-rank-low, as wf_cover


def score(e):
    e = np.asarray(e); ae = np.abs(e)
    return dict(n=len(e), med_abs=float(np.median(ae)), miss=float(10 ** np.median(ae)), bias=float(10 ** np.median(e)), high=float((e > 0).mean()))


# ---------------------------------------------------------------- controls
def ctrl_cens(P, A):
    st = json.load(open(ENS_STORED)); out = {}
    pairs = {"C-ENS": "ENSEMBLE", "C-PULL": "revert", "C-ECHO": "REPLAY_DAMPED", "C-LINE": "trend_only", "NAIVE": "naive", "CYCLE REPEAT": "cycle_repeat"}
    NEG = ("C-ENS", "revert")   # negative path: a deliberately WRONG pairing must give a nonzero diff, or the comparator cannot fail
    B = PT.get(F1107)
    runs = {"11-07 data (stored file's vintage)": (B, None), "12-19 data (this run)": (A, P)}
    for lab, (X, PP) in runs.items():
        res = {}
        for h in (180, 365, 730, 1095):
            for mine, theirs in list(pairs.items()) + [NEG]:
                rows = st[theirs][str(h)]; diffs = []
                for ti, e_st in rows:
                    d = B.D.days[ti]; t = X.D.idx(d)
                    if t + h > X.last: continue
                    if PP is not None:
                        if t not in PP: continue
                        f = PP[t][mine][h]
                    else:
                        f = None
                    if PP is None:
                        if (t, h) not in _CACHE_1107: _CACHE_1107[(t, h)] = forecasts_at(X, t, [h])
                        f = _CACHE_1107[(t, h)][mine][h]
                    if f is None: continue
                    diffs.append(abs((f - X.y[t + h]) - e_st))
                key = f"NEG {mine} vs {theirs}|{h}" if (mine, theirs) == NEG else f"{mine}|{h}"
                res[key] = dict(n=len(diffs), max_abs_diff=float(max(diffs)) if diffs else None)
        out[lab] = res
    return out


_CACHE_1107 = {}


def ctrl_bens(P, A):
    W = json.load(open(T2_STORED))["errors"]; out = {}
    B = PT.get(F1123)
    for lab, (X, PP) in {"11-23 data (stored file's vintage)": (B, None), "12-19 data (this run)": (A, P)}.items():
        res = {}
        for h in (180, 365, 730, 1095):
            for mine, fam in (("B-ENS", "ens"), ("B-PULL", "pull"), ("B-ECHO", "echo"), ("B-ENS", "pull")):   # last = negative path (wrong pairing)
                diffs = []
                for ds, e_st in W[f"T2|144|{fam}|{h}"]:
                    t = X.D.idx(dt.date.fromisoformat(ds))
                    if t + h > X.last: continue
                    if PP is not None:
                        if t not in PP: continue
                        f = PP[t][mine][h]
                    else:
                        key = ("1123", t, h)
                        if key not in _CACHE_1107: _CACHE_1107[key] = forecasts_at(X, t, [h])
                        f = _CACHE_1107[key][mine][h]
                    if f is None: continue
                    diffs.append(abs((f - X.y[t + h]) - e_st))
                key = f"NEG {mine} vs {fam}|{h}" if (mine, fam) == ("B-ENS", "pull") else f"{mine}|{h}"
                res[key] = dict(n=len(diffs), max_abs_diff=float(max(diffs)) if diffs else None)
        out[lab] = res
    return out


def ctrl_lookahead(A, P, leak):
    mx = 0.0; ncmp = 0; patt = True; per = {}
    for ds in LA_DATES:
        B = PT.truncated(MAIN, ds); t = B.last
        assert B.D.days[t] == A.D.days[t] == dt.date.fromisoformat(ds), ds
        fb = forecasts_at(B, t, HZ)
        fa = forecasts_at(A, t, HZ, leak=True) if leak else P[t]
        m_d = 0.0
        for m in MODELS:
            for h in HZ:
                x, y = fb[m][h], fa[m][h]
                patt &= (x is None) == (y is None)
                if x is None or y is None: continue
                d = abs(x - y); mx = max(mx, d); m_d = max(m_d, d); ncmp += 1
        per[ds] = m_d
    return dict(comparisons=ncmp, max_abs_diff=mx, same_pattern=bool(patt), per_date=per, passed=bool(mx == 0.0 and patt))


# ---------------------------------------------------------------- main
def main():
    t_start = time.time()
    A = PT.get(MAIN); D = A.D; TN = A.last; today = D.days[TN]
    assert str(today) == "2026-12-19" and round(D.P[TN]) == 47070, (today, D.P[TN])
    g13 = list(range(D.idx(WSTART["W13"]), TN, 7)); g16 = list(range(D.idx(WSTART["W16"]), TN, 7))
    assert set(g16) <= set(g13) and D.days[g13[0]] == WSTART["W13"] and D.days[g16[0]] == WSTART["W16"]
    WO = {"W13": g13, "W16": g16, "W19": [t for t in g16 if D.days[t] >= WSTART["W19"]], "W22": [t for t in g16 if D.days[t] >= WSTART["W22"]]}
    P = {t: forecasts_at(A, t, HZ) for t in g13}
    Lrep = {t: t - D.window_start(t) for t in g13}
    print(f"main forecasts: {len(g13)} origins x {len(HZ)} horizons, {time.time() - t_start:.1f}s")

    H = {}
    for h in HZ:
        pw = PRIMARY[h]; mat = {w: [t for t in WO[w] if t + h <= TN] for w in WORDER}
        prim = mat[pw]
        elig, excl = [], {}
        for m in MODELS:
            und = [t for t in prim if P[t][m][h] is None]
            if not und: elig.append(m); continue
            why = []
            if m in ("C-PULL", "B-PULL", "C-ENS", "B-ENS"):
                mp = min(t + 1 - h for t in und)
                if mp < MIN_PAIRS: why.append(f"< {MIN_PAIRS} residual pairs at lag h (fewest {max(0, mp)}, on {D.days[min(und)]})")
            if m in ("CYCLE REPEAT", "C-ENS", "B-ENS"):
                mxL = max(Lrep[t] for t in und)
                if mxL < h: why.append(f"h > replay length L (L {min(Lrep[t] for t in und)}-{mxL} d on those origins)")
            excl[m] = f"undefined on {len(und)} of {len(prim)} matured {pw} origins: " + "; ".join(why)
        elig_incl_unmatured = [m for m in MODELS if all(P[t][m][h] is not None for t in WO[pw])]
        err = {m: {t: P[t][m][h] - A.y[t + h] for t in g13 if t + h <= TN and P[t][m][h] is not None} for m in MODELS}
        wins = {}
        for w in WORDER:
            common = [t for t in mat[w] if all(t in err[m] for m in elig)]
            if w != pw and len(common) < MIN_WIN:
                wins[w] = dict(n=len(common), reported=False); continue
            cand = {m: score([err[m][t] for t in common]) for m in elig}
            wins[w] = dict(n=len(common), reported=True, first=str(D.days[common[0]]), last=str(D.days[common[-1]]),
                           dropped=len(mat[w]) - len(common), cand=cand, nonoverlap=round((common[-1] - common[0]) / h, 2), _common=common)
        # selection on the primary window
        C = wins[pw]["cand"]; best = min(C[m]["med_abs"] for m in elig)
        tie = [m for m in elig if C[m]["med_abs"] <= best + TIE]
        winner = min(tie, key=lambda m: (RANK[m], C[m]["med_abs"]))
        lowest = min(elig, key=lambda m: C[m]["med_abs"])
        pub = PREVIOUS[h]; assert pub in elig, (h, pub)
        for w in WORDER:
            if not wins[w]["reported"]: continue
            cm = wins[w].pop("_common")
            ew = np.array([err[winner][t] for t in cm]); ep = np.array([err[pub][t] for t in cm])
            aw, ap = np.abs(ew), np.abs(ep)
            r = dict(win=float((aw < ap).mean()), tie=float((aw == ap).mean()), gap=float(np.median(aw) - np.median(ap)))
            if winner == pub: r.update(ci90=[0.0, 0.0], eff_blocks=None, ci_note="winner is the previous default")
            else:
                ci, eb, nstart = boot_ci(aw, ap, h)
                r.update(ci90=ci, eff_blocks=eb, ci_note=("degenerate: one block covers the window, CI = point" if nstart == 1 else
                                                          "near-degenerate: < 2 effective blocks" if eb < 2 else ""))
            r["best_in_window"] = min(elig, key=lambda m: wins[w]["cand"][m]["med_abs"])
            wins[w]["vs_previous"] = wins[w]["vs_published"] = r      # the second name is the one zoo/run.py reads
        # REPORT ONLY, decides nothing: an excluded model that is defined on >= 52 matured primary origins, scored there beside the winner
        disc = {}
        for m in excl:
            dm = [t for t in prim if t in err[m]]
            if len(dm) >= MIN_WIN:
                disc[m] = dict(n=len(dm), first=str(D.days[dm[0]]), miss=score([err[m][t] for t in dm])["miss"], winner_miss=score([err[winner][t] for t in dm])["miss"],
                               previous_miss=score([err[pub][t] for t in dm])["miss"])
        # range + walk-forward coverage on the primary window
        es = sorted((t, err[winner][t]) for t in prim)
        q10, q90 = q_low([e for _, e in es], 0.10), q_low([e for _, e in es], 0.90)
        hit, tot = wf_cover(es, h); hit, tot = int(hit), int(tot)
        H[h] = dict(primary=pw, matured={w: len(mat[w]) for w in WORDER}, eligible=elig, excluded=excl, eligible_incl_unmatured=elig_incl_unmatured,
                    tie_set=tie, lowest=lowest, winner=winner, previous=pub, windows=wins, report_only_excluded=disc,
                    band=dict(q10=q10, q90=q90, lo_mult=10 ** (-q90), hi_mult=10 ** (-q10)),
                    coverage=dict(hit=hit, checks=tot, share=(hit / tot if tot else None)),
                    errors={m: [(str(D.days[t]), e) for t, e in sorted(err[m].items())] for m in MODELS if err[m]})
    print(f"scoring done {time.time() - t_start:.1f}s")

    # today's forecasts from the last close + 20-year extension of the 10-year winner
    h20 = (anniv(today, 20) - today).days
    FT = forecasts_at(A, TN, HZ + [h20])
    TODAY = {}
    for h in HZ:
        w = H[h]["winner"]; v = FT[w][h]; b = H[h]["band"]
        TODAY[h] = dict(date=str(today + dt.timedelta(h)), model=w, point=10 ** v, lo=10 ** v * b["lo_mult"], hi=10 ** v * b["hi_mult"],
                        previous=H[h]["previous"], previous_point=10 ** FT[H[h]["previous"]][h])
    w10 = H[3652]["winner"]; v20 = FT[w10][h20]
    EXT20 = dict(h=h20, date=str(today + dt.timedelta(h20)), model=w10, point=(10 ** v20 if v20 is not None else None),
                 label="beyond the tested history (longest test: 10 years)")

    # today control: the same models from a stored forecast log for this data (private file; independent code path)
    if os.path.exists(LOGF):
        logrec = [json.loads(x) for x in open(LOGF) if x.strip()]
        logrec = [r for r in logrec if r["data_through"] == str(today)][-1]
        mil = {m["h"]: m["mid"] for m in logrec["milestones"]}; lng = {m["h"]: m["trend"] for m in logrec["long_range"]}
        shd = {m["h"]: m["block_ols"] for m in logrec["shadow"]["lines"]}
        FT2 = forecasts_at(A, TN, [180, 365, 730, 1095, 1826, 7305])
        tc = [("C-ENS", h, mil[h]) for h in (180, 365, 730)] + [("C-LINE", h, lng[h]) for h in (1095, 1826)] + [("B-LINE", h, shd[h]) for h in (1095, 1826, 7305)]
        tmis = [(m, h, round(10 ** FT2[m][h]), v) for m, h, v in tc if round(10 ** FT2[m][h]) != v]
        TODAYCTRL = dict(compared=len(tc), mismatches=tmis, made=logrec["made"])
    else:
        TODAYCTRL = "SKIPPED"
    # controls
    print("controls ...")
    CE = ctrl_cens(P, A) if HAVE_CE else None; CB = ctrl_bens(P, A) if HAVE_CB else None
    LA = ctrl_lookahead(A, P, leak=False); LK = ctrl_lookahead(A, P, leak=True)
    elapsed = time.time() - t_start
    V = []
    if CE is None: V.append("SKIPPED: C-ENS vs stored ENSEMBLE errors (needs private stored files)")
    for lab, r in (CE or {}).items():
        c = r["C-ENS|365"]; ng = r["NEG C-ENS vs revert|365"]
        V.append(f"VERIFIED: C-ENS 365 vs stored ENSEMBLE [{lab}] → max |diff| {c['max_abs_diff']:.3g} on {c['n']} shared origins (negative path, C-ENS vs stored revert: {ng['max_abs_diff']:.3g} → comparator can fail)")
    if CB is None: V.append("SKIPPED: B-ENS vs stored block-clock errors (needs private stored files)")
    for lab, r in (CB or {}).items():
        c = r["B-ENS|365"]; ng = r["NEG B-ENS vs pull|365"]
        V.append(f"VERIFIED: B-ENS 365 vs stored T2|144|ens|365 [{lab}] → max |diff| {c['max_abs_diff']:.3g} on {c['n']} shared origins (negative path, B-ENS vs stored T2 pull: {ng['max_abs_diff']:.3g} → comparator can fail)")
    V.append(f"VERIFIED: look-ahead → {LA['comparisons']} comparisons, max diff {LA['max_abs_diff']:.3g} (same-undefined pattern {LA['same_pattern']}, "
             f"{'PASS' if LA['passed'] else 'FAIL'}); injected leak → {LK['max_abs_diff']:.3g} ({'fails as required' if not LK['passed'] else 'DID NOT FAIL: control broken'})")
    if TODAYCTRL == "SKIPPED": V.append("SKIPPED: today's figures vs the stored forecast log (private file absent)")
    else: V.append(f"VERIFIED: today's figures vs the stored forecast log for {today} (made {logrec['made']}: C-ENS 180/365/730, C-LINE 1095/1826, block shadow 1095/1826/7305) → {len(tc)} compared, {len(tmis)} mismatches {tmis if tmis else ''}")
    for v in V: print(v)

    os.makedirs(OUTD, exist_ok=True)
    meta = dict(prereg="PREREG-horizons-2026-12-20.md", data=os.path.basename(MAIN), data_through=str(today), price=D.P[TN],
                origins=dict(G13=[str(D.days[g13[0]]), str(D.days[g13[-1]]), len(g13)], G16=[str(D.days[g16[0]]), str(D.days[g16[-1]]), len(g16)]),
                runtime_s=round(elapsed, 1), made=str(dt.date.today()))
    json.dump(dict(meta=meta, horizons={str(h): H[h] for h in HZ}, today={str(h): TODAY[h] for h in HZ}, extension_20y=EXT20,
                   controls=dict(cens=CE, bens=CB, lookahead=LA, leak=LK, today=TODAYCTRL, verified=V)), open(RES_JSON, "w"), default=_js)
    params = dict(meta=dict(meta, note="Per-horizon winners for the live page (PREREG-horizons-2026-12-20.md). Errors log10 forecast-actual; "
                            "range = point x lo_mult .. point x hi_mult; print coverage beside the range (80% only where measured coverage is 75-85%)."),
                  models=DESC, horizons={})
    for h in HZ:
        R = H[h]; sc = {}
        for w in WORDER:
            x = R["windows"][w]
            if not x["reported"]: continue
            vp = x["vs_previous"]
            sc[w] = dict(n=x["n"], first=x["first"], last=x["last"], nonoverlap=x["nonoverlap"],
                         winner={k: x["cand"][R["winner"]][k] for k in ("miss", "bias", "high")},
                         previous={k: x["cand"][R["previous"]][k] for k in ("miss", "bias", "high")},
                         win_vs_previous=vp["win"], ci90_winner_minus_previous=vp["ci90"], best_in_window=vp["best_in_window"])
        cov = R["coverage"]
        params["horizons"][str(h)] = dict(label=LABEL[h], primary_window=R["primary"], winner=R["winner"], previous_default=R["previous"],
                                          band=R["band"], coverage=cov, coverage_meets_80=bool(cov["share"] is not None and cov["share"] >= 0.80),
                                          scorecard=sc, today_reference=TODAY[h])
    params["extension_20y"] = EXT20
    json.dump(params, open(PARAMS, "w"), indent=1, default=_js)
    write_md(H, TODAY, EXT20, CE, CB, LA, LK, V, meta)
    print("wrote", RES_JSON, PARAMS, RESULTS_MD, f"| {elapsed:.1f}s")


def _js(o):
    if hasattr(o, "item"): return o.item()
    raise TypeError(type(o))


def fx(v): return f"×{v:.2f}"
def usd(v): return f"${v:,.0f}"


def write_md(H, TODAY, EXT20, CE, CB, LA, LK, V, meta):
    L = []
    a = L.append
    a("# RESULTS — best-tested forecaster per horizon (6 months → 10 years) — 2026-12-20")
    a(f"Spec: `PREREG-horizons-2026-12-20.md` (frozen before any result), followed as written; literal readings listed under Deviations. "
      f"Script: `test_horizons.py` (runtime {meta['runtime_s']} s). Data: `data/{meta['data']}` (last close **{meta['data_through']}, {usd(meta['price'])}**). "
      f"Outputs: `data/horizons/results.json` (every error, stat, control) · `data/params-horizons.json` (live-page params).")
    a(f"Origins: G16 weekly {meta['origins']['G16'][0]} → {meta['origins']['G16'][1]} ({meta['origins']['G16'][2]}); G13 weekly {meta['origins']['G13'][0]} → "
      f"{meta['origins']['G13'][1]} ({meta['origins']['G13'][2]}). Errors log10, forecast − actual. Miss = 10^median|err|. Bias = 10^median(err) (>1 = ran high). "
      "High = share of origins where the forecast ran above the outcome. Win = share of origins where the winner's |err| < the previous default's. "
      "CI = moving-block bootstrap 90% CI of median|err_winner| − median|err_previous| (log10; negative = winner better).")
    a("")
    a("## Controls")
    for v in V: a(v)
    if CE:
        ce07 = CE["11-07 data (stored file's vintage)"]; ce19 = CE["12-19 data (this run)"]
        a("Component check, same stored file (max |diff|, n): " + " · ".join(
            f"{k.replace('|', ' ')} {ce07[k]['max_abs_diff']:.2g} (n {ce07[k]['n']}) / {ce19[k]['max_abs_diff']:.2g} (n {ce19[k]['n']})"
            for k in ("C-PULL|365", "C-ECHO|365", "C-LINE|365", "NAIVE|365", "CYCLE REPEAT|365", "C-ENS|180", "C-ENS|730", "C-ENS|1095")) + "  [11-07 data / 12-19 data]")
    if CB:
        cb23 = CB["11-23 data (stored file's vintage)"]; cb19 = CB["12-19 data (this run)"]
        a("Block components (T2|144): " + " · ".join(
            f"{k.replace('|', ' ')} {cb23[k]['max_abs_diff']:.2g} (n {cb23[k]['n']}) / {cb19[k]['max_abs_diff']:.2g} (n {cb19[k]['n']})"
            for k in ("B-PULL|365", "B-ECHO|365", "B-ENS|180", "B-ENS|730", "B-ENS|1095")) + "  [11-23 data / 12-19 data]")
    a(f"Look-ahead per truncation date (max diff): " + " · ".join(f"{d} {v:.2g}" for d, v in LA["per_date"].items())
      + f". Leak per date: " + " · ".join(f"{d} {v:.2g}" for d, v in LK["per_date"].items()) + ".")
    a("")
    a("## Summary — winner per horizon, scored on the primary window")
    a("| horizon | window (n) | winner | winner miss | previous default (miss) | CI90 winner − previous | 80% range (× point) | walk-forward coverage | today: point (80% range) |")
    a("|---|---|---|---|---|---|---|---|---|")
    for h in HZ:
        R = H[h]; w = R["windows"][R["primary"]]; vp = w["vs_previous"]; b = R["band"]; c = R["coverage"]; T = TODAY[h]
        ci = "— (same model)" if R["winner"] == R["previous"] else f"[{vp['ci90'][0]:+.3f}, {vp['ci90'][1]:+.3f}]" + ((" " + vp["ci_note"].split(":")[0]) if vp["ci_note"] else "")
        cov = f"{c['share']:.0%} ({c['hit']}/{c['checks']})" if c["checks"] else "unmeasured (0 checks)"
        a(f"| {LABEL[h]} ({h} d) | {R['primary']} ({w['n']}) | **{R['winner']}** | {fx(w['cand'][R['winner']]['miss'])} | {R['previous']} ({fx(w['cand'][R['previous']]['miss'])}) | "
          f"{ci} | {fx(b['lo_mult'])} – {fx(b['hi_mult'])} | {cov} | {usd(T['point'])} ({usd(T['lo'])} – {usd(T['hi'])}) on {T['date']} |")
    e = EXT20
    a(f"| 20 years ({e['h']} d) | — | {e['model']} (10-year winner, extended) | untested | — | — | — | — | {usd(e['point'])} on {e['date']}: *{e['label']}* |")
    a("")
    for h in HZ:
        R = H[h]; pw = R["primary"]; w = R["windows"][pw]
        a(f"## {LABEL[h]} — {h} d · primary {pw}")
        a(f"Matured origins: " + " · ".join(f"{k} {R['matured'][k]}" for k in WORDER) + f". Eligible (defined on every matured {pw} origin): {', '.join(R['eligible'])}.")
        if R["eligible_incl_unmatured"] != R["eligible"]:
            a(f"(Counting unmatured {pw} origins too would give: {', '.join(R['eligible_incl_unmatured'])}.)")
        for m, why in R["excluded"].items(): a(f"- excluded {m}: {why}")
        a("")
        a(f"| candidate ({pw}, {w['first']} → {w['last']}) | n | median miss | median log10 | bias | share high |")
        a("|---|---|---|---|---|---|")
        for m in sorted(R["eligible"], key=lambda m: w["cand"][m]["med_abs"]):
            s = w["cand"][m]; tag = " **← winner**" if m == R["winner"] else (" (previous)" if m == R["previous"] else "")
            a(f"| {m}{tag} | {s['n']} | {fx(s['miss'])} | {s['med_abs']:.4f} | {fx(s['bias'])} | {s['high']:.0%} |")
        vp = w["vs_previous"]
        for m, x in R["report_only_excluded"].items():
            a(f"- REPORT ONLY, decides nothing: excluded {m} on the {x['n']} origins where it is defined (from {x['first']}) scores {fx(x['miss'])}; winner {R['winner']} {fx(x['winner_miss'])} and previous {R['previous']} {fx(x['previous_miss'])} on the same origins.")
        a(f"Selection: lowest median {R['lowest']}; within 0.004 of it: {', '.join(R['tie_set'])} → winner **{R['winner']}** (simplest of that set).")
        if R["winner"] == R["previous"]:
            a(f"Winner is the previous default ({R['previous']}).")
        else:
            a(f"vs previous {R['previous']}: win {vp['win']:.0%} (ties {vp['tie']:.0%}) · gap {vp['gap']:+.4f} log10 · CI90 [{vp['ci90'][0]:+.4f}, {vp['ci90'][1]:+.4f}] "
              f"(effective blocks {vp['eff_blocks']}{'; ' + vp['ci_note'] if vp['ci_note'] else ''}) · non-overlapping origins {w['nonoverlap']}.")
        a("")
        a("| window | n | span | winner miss · bias · high | previous miss | win vs previous | CI90 | non-overlap | best in window |")
        a("|---|---|---|---|---|---|---|---|---|")
        for k in WORDER:
            x = R["windows"][k]
            if not x["reported"]: a(f"| {k} | {x['n']} | — | not reported (< 52 origins) | | | | | |"); continue
            s = x["cand"][R["winner"]]; p = x["cand"][R["previous"]]; q = x["vs_previous"]
            ci = "—" if R["winner"] == R["previous"] else f"[{q['ci90'][0]:+.3f}, {q['ci90'][1]:+.3f}]" + ((" " + q["ci_note"].split(":")[0]) if q["ci_note"] else "")
            a(f"| {k}{' (primary)' if k == pw else ''} | {x['n']}{' (' + str(x['dropped']) + ' dropped)' if x['dropped'] else ''} | {x['first']} → {x['last']} | "
              f"{fx(s['miss'])} · {fx(s['bias'])} · {s['high']:.0%} | {fx(p['miss'])} | {'—' if R['winner'] == R['previous'] else format(q['win'], '.0%')} | {ci} | {x['nonoverlap']} | "
              f"{q['best_in_window']} {fx(x['cand'][q['best_in_window']]['miss'])} |")
        b = R["band"]; c = R["coverage"]; T = TODAY[h]
        a(f"80% range: error q10 {b['q10']:+.4f} / q90 {b['q90']:+.4f} → point {fx(b['lo_mult'])} to {fx(b['hi_mult'])}. Walk-forward coverage (wf_cover, past matured errors ≥ 30): "
          + (f"**{c['share']:.1%}** ({c['hit']}/{c['checks']})." if c["checks"] else "**unmeasured** — no origin in the window has 30 matured earlier errors at this horizon."))
        a(f"Today ({meta['data_through']} close {usd(meta['price'])}) → {T['date']}: **{usd(T['point'])}** (80% range {usd(T['lo'])} – {usd(T['hi'])}); previous default {T['previous']} would say {usd(T['previous_point'])}.")
        a("")
    a("## 20 years")
    a(f"No 20-year outcome exists in the data. 10-year winner {EXT20['model']} extended to {EXT20['h']} d ({EXT20['date']}): **{usd(EXT20['point'])}** — "
      f"*{EXT20['label']}*. No range: the PREREG specifies none beyond the tested horizons.")
    a("")
    a("## Deviations (literal readings, each decided before seeing the numbers it affects)")
    for d in DEVIATIONS: a(f"- {d}")
    a("")
    a("## Added after the first run (presentation and extra controls only; nothing here changes a forecast, a score or a winner)")
    for d in POSTHOC: a(f"- {d}")
    a("")
    a("## Not checked")
    for d in NOT_CHECKED: a(f"- {d}")
    open(RESULTS_MD, "w").write("\n".join(L) + "\n")


DEVIATIONS = [
    "The ≥ 365-residual-pair rule (written for C-PULL) is applied to B-PULL too, since the PREREG builds B-LINE/B-PULL/B-ENS as \"the same three\"; an ENS is undefined wherever its PULL or its echo is.",
    "\"Defined on EVERY primary-window origin\" is read as every MATURED (scored) primary-window origin; the eligible set counting unmatured origins too is computed and printed only where it differs.",
    "CYCLE REPEAT is not in the PREREG's simplicity order; it is given no simplicity preference (ranked after ENS). This matters only if it falls inside a 0.004 tie set.",
    "Ties of equal simplicity (calendar vs block, which the PREREG makes equal) go to the lower median miss. \"Within 0.004\" is inclusive (≤).",
    "Non-primary windows score every horizon-eligible candidate on the origins where all of them are defined (n and any dropped origins printed). This bites only on W13 at short horizons, where 2013 origins sit before a full 210,000-block replay window exists.",
    "On 2013 origins `core.window_start` is clipped at the first data day (2010-07-18), so CYCLE REPEAT and the echoes replay a window shorter than 210,000 blocks there (report-only windows; no primary window is affected).",
    "Percentiles for the range use nearest-rank-low (`sorted[int(q·(n−1))]`), as wf_cover does. Walk-forward coverage runs wf_cover on the primary window's own error list only, so its past pool is that window's earlier matured errors.",
    "Bootstrap = test_planc_trend.stats's moving-block algorithm with the PREREG's 2,000 draws and seed 20261220, a fresh generator per window and horizon. Where one block covers the whole window it collapses to the point estimate and is marked degenerate.",
    "Non-overlapping origin count = (last scored origin − first origin) in days ÷ h.",
    "At 5 years the 365-pair rule removes C-PULL and B-PULL because of ONE origin: 2016-07-10 has 359 residual pairs at lag 1,826 (data start 2010-07-18). Read literally, \"defined on EVERY primary-window origin\" excludes them, so they do not compete at 5 years (identified while planning, before any score was computed).",
    "The 20-year extension uses the calendar anniversary (7,305 days); the tested 10-year horizon stays 3,652 days per the PREREG.",
    "Both reproduction controls run twice: on the stored file's own data vintage (code reproduction) and on the 2026-12-19 data (code + data revisions).",
    "wf_cover is copied verbatim from an earlier chart script; test_planc_trend.py has a __main__ guard and is imported.",
]
POSTHOC = [
    "Negative paths on both reproduction controls (a deliberately wrong pairing must give a nonzero diff), added because both controls came back exactly 0.",
    "Today control: this harness's C-ENS, C-LINE and block-line figures for 2026-12-19 against a stored forecast log for the same data (private; SKIPPED when absent).",
    "CI label \"near-degenerate\" where the bootstrap has fewer than 2 effective blocks (it was already computed; only the label is new).",
    "REPORT ONLY lines: an excluded model that is defined on ≥ 52 matured primary origins is scored on those origins beside the winner. These lines decide nothing; the frozen eligibility rule stands.",
]
NOT_CHECKED = [
    "Walk-forward coverage at horizons where no origin in the primary window has 30 matured earlier errors: unmeasurable by the PREREG's rule, so the range there carries no measured coverage.",
    "Effective sample size at 5–10 years: a handful of independent outcomes (non-overlapping counts above); the bootstrap CIs there are degenerate or near-degenerate and prove nothing.",
    "The 20-year figure: no outcome exists; it is an extension, not a test.",
]


if __name__ == "__main__":
    main()
