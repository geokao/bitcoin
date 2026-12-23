#!/usr/bin/env python3
"""zoo/run.py — the standing rival-model test (PROTOCOL.md v1.0, frozen 2026-12-21; Amendments A1-A3). Every shared rule lives in common.py.

Usage (from any directory; paths resolve relative to this file):
  python3 run.py --register ID [ID ...] | --register ALL   append registration lines to registered.jsonl; scores nothing
  python3 run.py --phase1                                  controls only (refuses unless every entry of batches 1 to 4 is registered)
  python3 run.py --controls                                the same controls without the registration gate (development)
  python3 run.py [--only ID]                               score every registered model (or one) against the shipped models
Options: --workers N (parallel nonlinear fits, default 8) · --dev-fits FILE (development fit cache, content-keyed; the
official cache is zoo/cache/, keyed by model sha + harness sha + data sha).
Needs the main data file with the PROTOCOL sha (get_data.py --end 2026-12-19; aborts otherwise) and zoo/data/extra-2026-12-23.json
(fetch_extra.py). Writes results.json and RESULTS.md (generated tables). Console: one line per new/changed model + a short totals
block. Report-only (never scored): each A-family model's value 7,305 days after the data end, and the untestable list."""
import os, sys, json, math, time, copy, argparse, datetime as dt
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common as C   # noqa: E402  (sets the BLAS thread env before numpy loads)
import numpy as np   # noqa: E402
import core          # noqa: E402

REG = os.path.join(HERE, "registered.jsonl")
CACHE = os.path.join(HERE, "cache")
OUT_JSON = os.path.join(HERE, "results.json")
OUT_MD = os.path.join(HERE, "RESULTS.md")
BATCH1 = ["C_LINE", "B_LINE", "CYCLE_REPEAT", "PLANC_T1", "PLANC_T3", "PLANC_T4", "PLANC_PERCENTILE", "SANTOSTASI_QUANTILE_GH",
          "SANTOSTASI_PL", "DACOINMINSTER", "BURGER_CORRIDOR", "LPPL_PERRENOD_M1A", "LPPL_PERRENOD_M1C", "BAQUERO_ORIGIN_SHIFT",
          "LOGGROWTH_GENERIC", "S2F_PLANB", "S2F_PLANB_FIXED", "S2I", "RAINBOW_2014", "METCALFE_ADDR", "MONSTER_BITCOIN_COM",
          "MONSTER_FAIRPRICE", "MULTI_SIGMOID", "HALVING_ANALOG",
          "REALIZED_PRICE", "MA200W", "MA4Y", "MAYER", "GOLDEN_RATIO", "THERMOCAP", "DELTA_CAP", "TOP_CAP",
          "MVRV", "MVRV_Z", "PUELL", "HASH_RIBBONS", "FEAR_GREED", "M2", "RSI_14", "DVOL", "R1", "R2"]
BATCH2 = ["S2F_463D", "S2FX", "HALVING_GEOMEAN",                                           # A
          "MVRV_EXTREME_BANDS", "AVG_PRICE", "INVESTOR_PRICE", "MA2Y_MULT",                  # B-anchor
          "AHR999", "PI_CYCLE", "PI_CYCLE_BOTTOM", "BPT_BANDS"]                              # B-signal
BATCH3 = ["EUTHYMIA",                                                                     # A (Amendment A2)
          "MACD_12_26_9", "BOLLINGER_PB", "MA_50_200"]                                    # B-signal
BATCH4 = ["GARCH_11_T", "TSMOM",                                                          # A (Amendment A3)
          "NVT_SIGNAL"]                                                                    # B-signal
BATCHES = BATCH1 + BATCH2 + BATCH3 + BATCH4
CHECKS_JSON = os.path.join(HERE, "checks.json")
UNTESTABLE_JSON = os.path.join(HERE, "untestable.json")
Y20 = 7305                                  # report-only: what each A-family model says 20 years after the data end
T_START = time.time()


def log(s): print(s, flush=True)


def day(D, t): return str(D.days[t])


# ================================================================ registration
def reg_lines():
    if not os.path.exists(REG): return []
    return [json.loads(l) for l in open(REG) if l.strip()]


def register(ids):
    hs = C.harness_sha(); lines = reg_lines(); n_new = 0
    for mid in ids:
        p = os.path.join(C.MODELS_DIR, mid + ".py")
        if not os.path.exists(p): log(f"  {mid}: no file zoo/models/{mid}.py — skipped"); continue
        ms = C.sha_file(p)
        if any(l["id"] == mid and l["model_sha"] == ms and l["harness_sha"] == hs for l in lines):
            log(f"  {mid}: already registered (model {ms[:12]}, harness {hs[:12]})"); continue
        shas = []
        for l in lines:
            if l["id"] == mid and l["model_sha"] not in shas: shas.append(l["model_sha"])
        rev = shas.index(ms) + 1 if ms in shas else len(shas) + 1
        rec = dict(id=mid, revision=rev, model_sha=ms, harness_sha=hs, utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        with open(REG, "a") as f: f.write(json.dumps(rec, sort_keys=True) + "\n")
        lines.append(rec); n_new += 1
    log(f"registered {n_new} new line(s); harness {hs[:12]}; registered.jsonl now {len(lines)} line(s)")


def registered_now(mid, hs):
    ms = C.sha_file(os.path.join(C.MODELS_DIR, mid + ".py"))
    return any(l["id"] == mid and l["model_sha"] == ms and l["harness_sha"] == hs for l in reg_lines())


# ================================================================ fit cache + parallel prefetch of nonlinear fits
_WD = None


def _winit():
    global _WD
    _WD = C.ZD()


def _wfit(mid, ts):
    m = C.from_module(C.load_model(mid)); C._MEMO_NEW.clear()
    for t in ts:
        m.point(_WD, t, 1)
    out = dict(C._MEMO_NEW); C._MEMO_NEW.clear()
    return mid, out


def fit_cache_path(mid, msha, hs, ds): return os.path.join(CACHE, f"fits-{mid}-{msha[:12]}-{hs[:12]}-{ds[:12]}.json")


def load_fits(paths):
    n = 0
    for p in paths:
        if os.path.exists(p):
            d = json.load(open(p)); C._MEMO.update(d["fits"]); n += len(d["fits"])
    return n


def prefetch(D, mods, workers, extra_t):
    """Nonlinear (weekly-grid) fits at every weekly origin from 2011-01-02 plus extra_t, in parallel; results enter the memo."""
    todo = []
    grid = sorted(set(C.pool_grid(D, "weekly", 1)) | set(extra_t))
    for mid, mod in mods.items():
        if mod.META.get("pool_grid") != "weekly" or "not implementable" in mod.META.get("status", ""): continue
        M = C.from_module(mod); need = []
        C.PROBE[0] = True                 # probe: which origins miss the memo (fit cache or an earlier model with the same fit)
        try:
            for t in grid:
                try:
                    M.point(D, t, 1)
                except C.MemoMiss:
                    need.append(t)
        finally:
            C.PROBE[0] = False
        if need: todo.append((mid, need))
    if not todo: return 0
    t0 = time.time(); jobs = []; n = 0
    with ProcessPoolExecutor(max_workers=workers, initializer=_winit) as ex:
        for mid, need in todo:
            k = max(1, len(need) // (workers * 2))
            for i in range(0, len(need), k): jobs.append(ex.submit(_wfit, mid, need[i:i + k]))
        for j in jobs:
            mid, out = j.result(); C._MEMO.update(out); n += len(out)
    log(f"  prefetch: {n} nonlinear fits for {len(todo)} model(s) in {time.time() - t0:.0f}s ({workers} workers)")
    return n


# ================================================================ forecasts
def forecast(D, M, t, h):
    """(L, U, point) with L/U None where no band (h > 90 or not scoreable); None if no point."""
    if h in C.NEAR:
        iv = C.interval(D, M, t, h)
        if iv is not None: return tuple(float(v) for v in iv)
    p = M.point(D, t, h)
    return None if p is None else (None, None, float(p))


def fdiff(a, b):
    if a is None and b is None: return 0.0
    if a is None or b is None: return math.inf
    d = 0.0
    for x, y in zip(a, b):
        if x is None and y is None: continue
        if x is None or y is None: return math.inf
        d = max(d, abs(x - y))
    return d


def rw_model(): return C.Model("RW_VOL", dict(id="RW_VOL", rule="control"), lambda D, t, h: float(D.y[t]))


def shipped_as_model(h):
    """The shipped model at h, under its own id (a control row)."""
    return C.shipped_model(h)


# ================================================================ scoring (shared by planted controls and rivals)
_DRAWS = {}


def origins_for(D, w, h): return C.window_origins(D, w, h)


def draws(D, w, h):
    k = (w, h)
    if k not in _DRAWS: _DRAWS[k] = C.master_draws(len(origins_for(D, w, h)), h)
    return _DRAWS[k]


def losses(D, M, h, orig):
    """Per-origin loss, error (point - y), coverage flag; nan where the model has no scoreable forecast."""
    L = np.full(len(orig), np.nan); E = np.full(len(orig), np.nan); K = np.full(len(orig), np.nan)
    for i, t in enumerate(orig):
        y = float(D.y[t + h]); f = forecast(D, M, t, h)
        if f is None: continue
        lo, hi, p = f
        if h in C.NEAR:
            if lo is None: continue
            L[i] = C.winkler(lo, hi, y); K[i] = 1.0 if lo <= y <= hi else 0.0
        else:
            L[i] = abs(p - y)
        E[i] = p - y
    return L, E, K


def row_for(D, M, h, w, orig, Ls, extra_mask=None, meta=None, cached=None):
    """One results row: rival vs shipped on the intersection (and extra_mask), bootstrap CI with the shared draws of this
    length (primary window; subsets by masking), bin. cached = (L, E, K) arrays already computed for these origins."""
    meta = meta or M.meta
    Lr, Er, Kr = cached if cached is not None else losses(D, M, h, orig)
    mask = np.isfinite(Lr) & np.isfinite(Ls)
    if extra_mask is not None: mask &= extra_mask
    n = int(mask.sum()); eb = round(n / C.block(h), 2)
    row = dict(id=meta["id"], kin=meta.get("kin"), family=meta.get("family"), rule=meta.get("rule"),
               ours=h in (meta.get("ours") or []), n=n, start=day(D, orig[int(np.argmax(mask))]) if n else None, eff_blocks=eb, window=w)
    if n == 0:
        row.update(status="no scoreable origins", bin=None); return row, None
    sr = C.agg(Lr[mask], h); ss = C.agg(Ls[mask], h)
    bd = C.boot_diffs(Lr, Ls, mask, draws(D, w, h), h)
    ci = [float(np.nanpercentile(bd, 5)), float(np.nanpercentile(bd, 95))]
    diff = sr - ss
    e = Er[mask]
    row.update(score=sr, shipped_score=ss, diff=diff, ci90=ci, bin=C.bin_of(diff, ci),
               point_miss=float(10 ** np.median(np.abs(e))), bias=float(10 ** np.median(e)), share_high=float(np.mean(e > 0)),
               coverage=float(np.mean(Kr[mask])) if h in C.NEAR else None)
    scoreable = n >= C.MIN_N and eb >= C.MIN_EB
    row["decidable"] = bool(scoreable and h <= C.DECIDABLE_MAX)
    row["status"] = ("decidable" if row["decidable"] else "shown (not decidable: " +
                     ("n < 52 or < 8 effective blocks" if not scoreable else "length > 365") + ")")
    return row, (n, -diff, -bd)            # improvement = shipped - rival


def entry_mask(D, meta, orig, h):
    """Origins a rule may be scored on (PROTOCOL § 5): A-fixed after `published` · C from 2022-01-02 (W22) · R on MVRV < 1."""
    rule = meta.get("rule"); m = np.ones(len(orig), bool)
    if rule == "A-fixed":
        pub = dt.date.fromisoformat(meta["published"]); m &= np.array([D.days[t] > pub for t in orig])
    for w in (meta.get("windows") or []):
        m &= np.array([D.days[t] >= C.WSTART[w] for t in orig])
    if rule == "R":
        m &= np.array([bool(np.isfinite(D.mvrv[t]) and D.mvrv[t] < 1) for t in orig])
    return m


def counted_reason(meta, h, row, check, count_planted=False):
    """None if the row counts toward the decision at h (PROTOCOL § 7), else why it is shown only."""
    fam, rule = meta.get("family"), meta.get("rule")
    if not row.get("decidable"): return "not decidable"
    if fam == "planted" and count_planted: return None
    if h in (meta.get("ours") or []): return "ours at this length"
    if rule == "A-fixed": return "A-fixed (shown, never counted)"
    if fam == "B": return "family B (rule ours)"
    if fam == "R": return "family R (report-only)"
    if fam == "planted": return "planted control"
    if fam == "C": return None                         # the protocol's own rule on vendor data: not a reimplementation
    if not check or check.get("value") is None: return "unverified reimplementation (no check)"
    if not check.get("passed"): return "unverified reimplementation (check failed)"
    return None


def fc_cache_path(mid, msha, hs, ds): return os.path.join(CACHE, f"fc-{mid}-{msha[:12]}-{hs[:12]}-{ds[:12]}.json")


def cached_losses(D, M, h, orig, path_fn):
    """(L, E, K) for this model at h over orig, from zoo/cache/ when (model sha, harness sha, data sha) match."""
    p = path_fn(); key = str(h)
    blob = json.load(open(p)) if os.path.exists(p) else {}
    if key in blob and blob[key]["n_orig"] == len(orig):
        arr = lambda v: np.array([np.nan if x is None else x for x in v], float)
        return (arr(blob[key]["L"]), arr(blob[key]["E"]), arr(blob[key]["K"])), False
    L, E, K = losses(D, M, h, orig)
    lst = lambda a: [None if not np.isfinite(x) else float(x) for x in a]
    blob[key] = dict(n_orig=len(orig), L=lst(L), E=lst(E), K=lst(K))
    os.makedirs(CACHE, exist_ok=True); json.dump(blob, open(p + ".tmp", "w")); os.replace(p + ".tmp", p)
    return (L, E, K), True


def earlier_scores(D, h, meta, orig, Ls, paths):
    """Scores of earlier revisions of an id at h, read from their cached per-origin losses (same harness + data sha)."""
    out = []
    for rev, path in paths:
        blob = json.load(open(path)) if os.path.exists(path) else {}
        b = blob.get(str(h))
        if not b or b["n_orig"] != len(orig): continue
        L = np.array([np.nan if x is None else x for x in b["L"]], float)
        m = np.isfinite(L) & np.isfinite(Ls) & entry_mask(D, meta, orig, h)
        if m.any(): out.append(dict(revision=rev, n=int(m.sum()), score=C.agg(L[m], h), shipped_score=C.agg(Ls[m], h)))
    return out


def score_length(D, h, entries, checks, cache_paths=None, count_planted=False, earlier=None):
    """Every entry vs the shipped model at h. entries: {id: Model}; checks: {id: check result}. Returns the length block."""
    w = C.primary(h); orig = origins_for(D, w, h)
    Ls, _, _ = losses(D, shipped_as_model(h), h, orig)
    rows = []; cands = []; new = []
    for mid, M in entries.items():
        meta = M.meta
        if "not implementable" in meta.get("status", ""):
            rows.append(dict(id=mid, kin=meta.get("kin"), family=meta.get("family"), status=meta["status"], counted=False)); continue
        if meta.get("rule") in ("B-anchor", "B-signal", "R") and h > C.DECIDABLE_MAX or meta.get("rule") == "C" and h not in C.NEAR:
            rows.append(dict(id=mid, kin=meta.get("kin"), family=meta.get("family"), status="not defined at this length", counted=False)); continue
        cached = None
        if cache_paths and mid in cache_paths:
            cached, was_new = cached_losses(D, M, h, orig, cache_paths[mid])
            if was_new: new.append(mid)
        r, c = row_for(D, M, h, w, orig, Ls, extra_mask=entry_mask(D, meta, orig, h), cached=cached)
        why = counted_reason(meta, h, r, checks.get(mid), count_planted) if r.get("n") else "no scoreable origins"
        if earlier and earlier.get(mid): r["earlier_revisions"] = earlier_scores(D, h, meta, orig, Ls, earlier[mid])
        r["counted"] = why is None; r["shown_because"] = why
        if why is None and c: cands.append(c)
        rows.append(r)
    p = C.reality_check(cands, draws(D, w, h), h) if cands else None
    counted = [r for r in rows if r.get("counted")]
    return dict(shipped=C.SHIPPED[h], window=w, n_origins=len(orig), shipped_score=float(C.agg(Ls[np.isfinite(Ls)], h)),
                rows=rows, counts=C.kin_counts(counted), denominator=dict(models=len(counted), kin=len({r["kin"] for r in counted})),
                reality_check_p=p), new


# ================================================================ controls
def ctrl_shipped(D, out):
    """Shipped rows reproduce data/nearterm and data/horizons stored scores (max |diff| 0)."""
    N = json.load(open(C.NEAR_STORED)); H = json.load(open(C.HOR_STORED)); res = {}
    near_key = {1: ("a2", "N0"), 7: ("t", "N6"), 30: ("t", "N0"), 90: ("t", "N0")}
    for h in C.HZ:
        w = C.primary(h); orig = origins_for(D, w, h); M = shipped_as_model(h)
        if h in C.NEAR:
            src, mk = near_key[h]
            tab = N["addendum2_1d_posthoc"]["tables"]["W16"][mk] if src == "a2" else N["tables"]["W16"][str(h)][mk]
            rows = N["addendum2_1d_posthoc"]["origins"][mk] if src == "a2" else N["origins"][str(h)][mk]
            sc = []; rd = 0.0; byd = {r[0]: r for r in rows}
            for t in orig:
                lo, hi, p = forecast(D, M, t, h); y = float(D.y[t + h]); sc.append(C.winkler(lo, hi, y))
                r = byd[day(D, t)]
                rd = max(rd, max(abs(round(v, 6) - s) for v, s in zip((lo, hi, p, y), r[1:5])))
            mean = float(np.mean(sc)); d = abs(mean - tab["mean_score"])
            res[h] = dict(model=C.SHIPPED[h], n=len(sc), n_stored=tab["n"], score=mean, stored=tab["mean_score"], diff=d, rows_max_diff_6dp=rd)
        else:
            stored_m = "B-ENS" if C.SHIPPED[h] == "B_ENS" else "B-LINE"
            st = {d_: e for d_, e in H["horizons"][str(h)]["errors"][stored_m]}
            tab = H["horizons"][str(h)]["windows"][w]["cand"][stored_m]
            errs = []; ed = 0.0
            for t in orig:
                p = M.point(D, t, h); e = p - float(D.y[t + h]); errs.append(e)
                ed = max(ed, abs(e - st[day(D, t)]))
            med = float(np.median(np.abs(errs))); d = abs(med - tab["med_abs"])
            res[h] = dict(model=C.SHIPPED[h], n=len(errs), n_stored=tab["n"], score=med, stored=tab["med_abs"], diff=d, errors_max_diff=ed)
    out["shipped_reproduction"] = res
    return res


def ctrl_boot_equivalence(D, out):
    """The shared bootstrap reproduces the frozen tests' CIs: 7 d RW_VOL - PULL_VOL (nearterm ci_90 W16 N0-N6) and
    180 d B-ENS - C-ENS (horizons vs_published ci90)."""
    N = json.load(open(C.NEAR_STORED)); H = json.load(open(C.HOR_STORED)); res = {}
    h = 7; orig = origins_for(D, "W16", h); Ls, _, _ = losses(D, shipped_as_model(h), h, orig); Lr, _, _ = losses(D, rw_model(), h, orig)
    bd = C.boot_diffs(Lr, Ls, np.ones(len(orig), bool), draws(D, "W16", h), h)
    ci = [float(np.percentile(bd, 5)), float(np.percentile(bd, 95))]; st = N["ci_90"]["W16"]["7"]["N0-N6"]
    res["7d RW_VOL-PULL_VOL"] = dict(ci=ci, stored=[st["lo"], st["hi"]], diff=max(abs(ci[0] - st["lo"]), abs(ci[1] - st["hi"])))
    h = 180; orig = origins_for(D, "W16", h)
    cens = C.Model("C_ENS", dict(id="C_ENS"), lambda DD, t, hh: _c_ens(DD, t, hh))
    Lb, _, _ = losses(D, shipped_as_model(h), h, orig); Lc, _, _ = losses(D, cens, h, orig)
    bd = C.boot_diffs(Lb, Lc, np.ones(len(orig), bool), draws(D, "W16", h), h)
    ci = [float(np.percentile(bd, 5)), float(np.percentile(bd, 95))]; st = H["horizons"]["180"]["windows"]["W16"]["vs_published"]["ci90"]
    res["180d B_ENS-C_ENS"] = dict(ci=ci, stored=st, diff=max(abs(ci[0] - st[0]), abs(ci[1] - st[1])))
    out["bootstrap_equivalence"] = res
    return res


def _c_ens(D, t, h):
    """test_horizons C-ENS (published 2026-11 model): (calendar pull + damped calendar echo) / 2, pull needs >= 365 pairs."""
    if t + 1 - h < C.MIN_PAIRS: return None
    pu = core.f_revert(D.D, t, [h])(h); e = core.f_replay(D.D, t, damp=True)(h)
    return None if (pu is None or e is None) else (pu + e) / 2


def ctrl_lookahead(Dfull, models, cuts, label, Dmaker=None, hs=None):
    """max |forecast(full) - forecast(truncated)| at origin = each cut date, over every model and length. Also counts, per model,
    the comparisons where both forecasts exist (a model that is None everywhere passes vacuously) and definedness mismatches."""
    per = {}; worst = 0.0; fin = 0.0; ncmp = 0; mism = 0; defined = {}
    for c in cuts:
        Dc = Dmaker(c) if Dmaker else C.ZD(cut=c)
        t = Dc.last; assert Dfull.days[t] == Dc.days[t] == dt.date.fromisoformat(c)
        for mid, M in models.items():
            for h in (hs or C.HZ):
                a_, b_ = forecast(Dfull, M, t, h), forecast(Dc, M, t, h)
                d = fdiff(a_, b_); ncmp += 1
                if a_ is not None and b_ is not None: defined[mid] = defined.get(mid, 0) + 1
                if d == math.inf: mism += 1
                elif d > fin: fin = d
                if d > per.get(mid, (-1, None))[0]: per[mid] = (d, f"{c} h{h}")
                worst = max(worst, d)
    return dict(worst=worst, finite=fin, mismatches=mism, comparisons=ncmp, per=per, defined=defined)


def ctrl_cache_order(D, models, ts):
    """Extra control (beyond PROTOCOL § 9): every model's point on a FRESH data object, with the models run in REVERSE order, must
    equal the main run's. A data-cache key one model fills and another reads shows up here; the look-ahead check cannot see it
    (it runs the models in the same order at every cut). A planted pair sharing one key must be flagged."""
    def run(D2, ms):
        worst, n, bad = 0.0, 0, set()
        for mid in reversed(list(ms)):
            M = ms[mid]
            for t in ts:
                for h in C.HZ:
                    a = M.point(D2, t, h); b = M.point(D, t, h)
                    if (a is None) != (b is None): bad.add(mid); continue
                    if a is None: continue
                    n += 1; d = abs(a - b)
                    if d > 0: bad.add(mid); worst = max(worst, d)
        return worst, n, sorted(bad)
    worst, n, bad = run(C.ZD(), models)
    def planted(val):
        return lambda DD, t, h: DD.cache.setdefault("planted_shared_key", val)
    pm = {"PLANT_X": C.Model("PLANT_X", dict(id="PLANT_X"), planted(1.0)), "PLANT_Y": C.Model("PLANT_Y", dict(id="PLANT_Y"), planted(2.0))}
    for M in pm.values(): M.point(D, ts[0], 1)                     # forward order on the main object
    _, _, pbad = run(C.ZD(), pm)
    D.cache.pop("planted_shared_key", None)
    return dict(max_diff=worst, compared=n, differing=bad, planted_flagged=bool(pbad))


def ctrl_checks(D, mods, out):
    """A-wf: the reimplementation refit to the author's data end must reproduce the published figure (PROTOCOL § 9).
    A-fixed: the forecast uses the author's published coefficients, so the same comparison is only a data-match diagnostic
    (does our data give the author's fit?); it is printed, labelled as such, and never gates anything (A-fixed is never counted)."""
    res = {}
    for mid, mod in mods.items():
        ck = mod.META.get("check")
        if not ck: res[mid] = dict(value=None, status="no check"); continue
        if not hasattr(mod, "check_value"): res[mid] = dict(value=None, status="check stated, no check_value()"); continue
        t = D.idx(dt.date.fromisoformat(ck["fit_end"]))
        v = mod.check_value(D, t); pub = ck["value"]; mode = ck.get("compare", "abs")
        if mode == "log10": gap = abs(math.log10(v / pub))
        elif mode == "date": gap = abs((dt.date.fromisoformat(v) - dt.date.fromisoformat(pub)).days)
        else: gap = abs(v - pub)
        res[mid] = dict(value=v, published=pub, tolerance=ck["tolerance"], gap=gap, passed=bool(gap <= ck["tolerance"]),
                        fit_end=ck["fit_end"], quantity=ck["quantity"], secondary=bool(ck.get("secondary")),
                        role="data-match diagnostic (forecast uses the published coefficients)" if mod.META["rule"] == "A-fixed"
                        else "reimplementation check")
    out["checks"] = res
    return res


def ctrl_checks_file(mods, out):
    """Every model file's stated check figure must equal the public checks.json entry (figure, fit end, source URL); the
    comparison is also run once on a perturbed copy, which must be flagged."""
    pub = {r["id"]: r for r in json.load(open(CHECKS_JSON))["checks"]}
    def mism(m, ck, row):
        if row is None: return ["missing from checks.json"]
        bad = [k for k, a, b in (("figure", ck["value"], row["figure"]), ("date", ck["fit_end"], row["date"]),
                                 ("source_url", ck["source"], row["source_url"])) if a != b]
        return bad
    res = {}
    for mid, mod in mods.items():
        ck = mod.META.get("check")
        if ck: res[mid] = mism(mid, ck, pub.get(mid))
    extra = sorted(set(pub) - set(res))
    m0 = next(iter(res), None)
    can_fail = bool(m0) and bool(mism(m0, dict(mods[m0].META["check"], value="perturbed"), pub.get(m0)))
    r = dict(compared=len(res), mismatched={k: v for k, v in res.items() if v}, in_checks_json_only=extra, perturbed_copy_flagged=can_fail)
    out["checks_file"] = r
    return r


def partition_problems(rows, registered, untestable_ids, mapped, shipped):
    """Problems with the first-search placements: a row on no list, on two or more, or placed where the lists disagree."""
    bad = []; seen = set()
    for r in rows:
        i, pl, as_ = r["id"], r["placed"], r.get("as") or []
        if i in seen: bad.append(f"{i}: listed twice in first_search")
        seen.add(i)
        on = dict(registered=i in registered or (pl == "registered" and bool(as_) and all(a in registered for a in as_)),
                  untestable=i in untestable_ids,
                  mapped=i in mapped and i not in mapped[i],          # a name found again under its own registered id is not a second placement
                  shipped_baseline=pl == "shipped_baseline" and bool(as_) and all(a in shipped for a in as_),
                  own=pl == "own")
        hits = [k for k, v in on.items() if v]
        if len(hits) != 1: bad.append(f"{i}: on {len(hits)} lists ({', '.join(hits) or 'none'})")
        elif hits[0] != pl: bad.append(f"{i}: placed {pl}, found {hits[0]}")
        elif pl == "mapped" and sorted(as_) != sorted(mapped[i]): bad.append(f"{i}: maps to {as_} here, {mapped[i]} in mapped_to_existing")
    return bad


def ctrl_partition(out):
    """Amendment A2 (c): every first-search row sits in exactly one of registered / untestable / mapped / shipped baseline / own.
    Registered = a batch id with a model file; untestable and mapped = the lists in untestable.json; shipped = common.SHIPPED.
    The same test on a perturbed copy (one row also put on the untestable list, one row's placement changed) must flag both."""
    ut = json.load(open(UNTESTABLE_JSON)); rows = ut["first_search"]["rows"]
    registered = {m for m in BATCHES if os.path.exists(os.path.join(C.MODELS_DIR, m + ".py"))}
    uids = {r["id"] for r in ut["untestable"]}
    mapped = {r["id"]: [x.strip() for x in r["maps_to"].split(",")] for r in ut["mapped_to_existing"]}
    shipped = set(C.SHIPPED.values())
    bad = partition_problems(rows, registered, uids, mapped, shipped)
    counts = {k: sum(r["placed"] == k for r in rows) for k in ("registered", "untestable", "mapped", "shipped_baseline", "own")}
    reg = next((r for r in rows if r["placed"] == "registered"), None); unt = next((r for r in rows if r["placed"] == "untestable"), None)
    flagged = None
    if reg and unt:
        pert = [dict(r, placed="registered", **{"as": [r["id"]]}) if r is unt else r for r in rows]
        pb = partition_problems(pert, registered, uids | {reg["id"]}, mapped, shipped)
        flagged = any(x.startswith(reg["id"] + ":") for x in pb) and any(x.startswith(unt["id"] + ":") for x in pb)
    r = dict(rows=len(rows), counts=counts, problems=bad, perturbed_copy_flagged=flagged)
    out["first_search_partition"] = r
    return r


def y20_listing(D, models):
    """Report-only (Amendment A1 (d)): each A-family model's log10 point 7,305 days after the data end. Never scored."""
    rows = []
    for mid, M in models.items():
        me = M.meta
        if me.get("family") != "A": continue
        try:
            v = M.point(D, D.last, Y20); err = None
        except Exception as e:      # a model whose formula is undefined that far out
            v, err = None, f"{type(e).__name__}"
        rows.append(dict(id=mid, name=me.get("name"), rule=me.get("rule"), kin=me.get("kin"), ours_long=bool(set(me.get("ours", [])) & {1826, 3652}),
                         log10=v, usd=None if v is None else 10 ** v, note=err or ("" if v is not None else (me.get("status") if "not implementable" in me.get("status", "") else "no value at 20 years"))))
    rows.sort(key=lambda r: (r["usd"] is None, r["usd"] or 0))
    return dict(origin=day(D, D.last), target=str(D.days[D.last] + dt.timedelta(Y20)), days=Y20,
                note="report-only: no model is tested at 20 years; A-fixed rows use the published coefficients, A-wf rows the fit to the data end",
                rows=rows)


STOP_TOL = 1e-9


def failed_controls(sr, be, la, co, leaks, rp, pl):
    """The controls whose failure ends a run before any rival is scored (Amendment A3 (g)). A failed published-figure check is not one of
    them: it keeps its entry uncounted (PROTOCOL § 4)."""
    bad = [f"shipped row {h} d" for h, r in sr.items() if not (r["diff"] <= STOP_TOL and r["n"] == r["n_stored"])]
    bad += [f"bootstrap {k}" for k, r in be.items() if not r["diff"] <= STOP_TOL]
    if la["worst"] != 0: bad.append("look-ahead: " + ", ".join(sorted(m for m, v in la["per"].items() if v[0] > 0)))
    if co["differing"] or not co["planted_flagged"]: bad.append("cache isolation")
    bad += [f"leak not detected: {k}" for k, v in leaks.items() if not v["worst"] > 0]
    if (rp["checked"] and not rp["passed"]) or not rp["leaked_pool_raises"]: bad.append("R pools")
    for h, r in pl.items():
        o, c = r["rows"]
        if h <= C.DECIDABLE_MAX and not (o["bin"] == "lower" and r["p"] is not None and r["p"] < 0.05): bad.append(f"planted oracle {h} d")
        if c["bin"] != "tied": bad.append(f"planted copy {h} d")
    return bad


def ctrl_stop(**kw):
    """(controls that failed, broken copies that stop the run, broken copies tried): each control is broken once on a copy, and every copy must stop the run"""
    first = lambda v: next(iter(v.values()))
    tests = [("sr", lambda v: first(v).update(diff=1e-3)), ("sr", lambda v: first(v).update(n=1)), ("be", lambda v: first(v).update(diff=1e-3)),
             ("la", lambda v: v.update(worst=1e-12)), ("co", lambda v: v.update(differing=["X"])), ("co", lambda v: v.update(planted_flagged=False)),
             ("leaks", lambda v: first(v).update(worst=0.0)), ("rp", lambda v: v.update(checked=1, passed=False)), ("rp", lambda v: v.update(leaked_pool_raises=False)),
             ("pl", lambda v: v[365]["rows"][0].update(bin="tied")), ("pl", lambda v: v[365].update(p=0.2)), ("pl", lambda v: v[365]["rows"][1].update(bin="lower"))]
    base = failed_controls(**kw); hit = 0
    for k, f in tests:
        x = copy.deepcopy(kw); f(x[k]); hit += len(failed_controls(**x)) > len(base)
    return base, hit, len(tests)


def ctrl_planted(D, out):
    """ORACLE (point = true y_{t+h}) must be 'lower' with p < 0.05 at every decidable length; COPY of shipped must be 'tied'.
    Runs through the same score_length path as the rivals (the planted pair is the only counted set here)."""
    res = {}
    for h in C.HZ:
        ora = C.Model("ORACLE", dict(id="ORACLE", kin="PLANTED_O", family="planted", ours=[], status="planted"),
                      lambda DD, t, hh: float(DD.y[t + hh]) if t + hh <= DD.last else None)
        cop = C.Model("COPY", dict(id="COPY", kin="PLANTED_C", family="planted", ours=[], status="planted"),
                      lambda DD, t, hh, _h=h: C.shipped_point(DD, _h, t) if hh == _h else None)
        blk, _ = score_length(D, h, {"ORACLE": ora, "COPY": cop}, {}, count_planted=True)
        res[h] = dict(rows=blk["rows"], p=blk["reality_check_p"], shipped_score=blk["shipped_score"], counts=blk["counts"])
    out["planted"] = res
    return res


def ctrl_r_pool(D, Rmods):
    """R pools: assert max(u) + h <= t at every origin (and show the assertion can fail on a leaked pool)."""
    C.R_ASSERTS.update(checked=0, max_excess=-10 ** 9)
    for M in Rmods.values():
        for h in [x for x in C.HZ if x <= C.DECIDABLE_MAX]:
            for t in sorted(set(C.window_origins(D, "W13", h)) | {D.last}):
                forecast(D, M, t, h)
    checked, excess = C.R_ASSERTS["checked"], C.R_ASSERTS["max_excess"]      # snapshot BEFORE the self-test mutates the counters
    can_fail = False
    try:
        t = D.idx(dt.date(2019, 1, 6)); us = np.arange(0, min(t, D.last - 30) + 1); C._r_check(us, t, 30)
    except AssertionError:
        can_fail = True
    C.R_ASSERTS.update(checked=checked, max_excess=excess)
    return dict(checked=checked, max_excess=excess, passed=bool(checked > 0 and excess <= 0), leaked_pool_raises=can_fail)


def r2_forward(D, R2):
    out = []
    for h in [x for x in C.HZ if x <= C.DECIDABLE_MAX]:
        iv = C.r_interval("R2", D, D.last, h)
        if iv is None: continue
        lo, hi, p = iv
        out.append(dict(origin=day(D, D.last), h=h, target=str(D.days[D.last] + dt.timedelta(h)), mvrv=float(D.mvrv[D.last]),
                        regime="MVRV<1 (R2 active)" if D.mvrv[D.last] < 1 else "MVRV>=1 (R2 = shipped)",
                        point_usd=10 ** p, low_usd=None if lo is None else 10 ** lo, high_usd=None if hi is None else 10 ** hi))
    return out


# ================================================================ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--register", nargs="+"); ap.add_argument("--controls", action="store_true"); ap.add_argument("--phase1", action="store_true")
    ap.add_argument("--only"); ap.add_argument("--workers", type=int, default=8); ap.add_argument("--dev-fits")
    a = ap.parse_args()
    if a.register:
        register(BATCHES if a.register == ["ALL"] else a.register); return
    if not os.path.exists(C.CM_FILE): log(f"ABORT: main data file not found ({os.path.basename(C.CM_FILE)}): run get_data.py --end {C.DATA_END}"); sys.exit(2)
    cm_sha = C.sha_file(C.CM_FILE)
    if cm_sha != C.DATA_SHA_PROTOCOL:
        log(f"ABORT: main data file sha {cm_sha[:12]} is not the PROTOCOL's {C.DATA_SHA_PROTOCOL[:12]} (get_data.py --end {C.DATA_END})"); sys.exit(2)
    hs = C.harness_sha(); ds = C.data_sha()
    ids = [a.only] if a.only else [m for m in BATCHES if os.path.exists(os.path.join(C.MODELS_DIR, m + ".py"))]
    ids += [m for m in C.model_ids() if m not in ids and not a.only]
    if a.phase1:
        missing = [m for m in BATCHES if not registered_now(m, hs)]
        if missing:
            log(f"REFUSED: {len(missing)} batch entr(ies) have no registration line for the current (model sha, harness {hs[:12]}): {', '.join(missing[:6])}…"); sys.exit(2)
    if not (a.phase1 or a.controls):                     # PROTOCOL § 8: refuse any model with no registration line for its current shas
        unreg = [m for m in ids if not registered_now(m, hs)]
        if unreg:
            log(f"REFUSED (no registration line for the current model sha + harness {hs[:12]}): {', '.join(unreg)}")
        ids = [m for m in ids if m not in unreg]
        if not ids: sys.exit(2)
    log(f"harness {hs[:12]} · data {ds[:12]} (main file {cm_sha[:12]} = PROTOCOL § 2) · {len(ids)} model(s)")
    mods = {m: C.load_model(m) for m in ids}
    shas = {m: C.sha_file(mods[m].PATH) for m in ids}
    D = C.ZD()
    # fit cache
    if a.dev_fits and os.path.exists(a.dev_fits):
        C._MEMO.update(json.load(open(a.dev_fits))); log(f"  dev fit cache: {len(C._MEMO)} fits loaded")
    elif not a.dev_fits:
        n = load_fits([fit_cache_path(m, shas[m], hs, ds) for m in ids]); log(f"  fit cache: {n} fits loaded from zoo/cache/")
    have = len(C._MEMO)
    extra_t = [D.last] + [D.idx(dt.date.fromisoformat(c)) for c in C.LA_DATES]
    prefetch(D, mods, a.workers, extra_t)
    out = dict(meta=dict(protocol="PROTOCOL.md v1.0 (frozen 2026-12-21) + Amendments A1-A3", phase="1 (controls only; no rival scored)",
                         harness_sha=hs, data_sha=ds, coinmetrics_file_sha=cm_sha, protocol_data_sha=C.DATA_SHA_PROTOCOL,
                         data_end=day(D, D.last), made_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
    lines = []
    # 1 shipped reproduction
    sr = ctrl_shipped(D, out)
    for h, r in sr.items():
        extra = f"rows max |diff| (6 dp) {r['rows_max_diff_6dp']:.1g}" if h in C.NEAR else f"per-origin errors max |diff| {r['errors_max_diff']:.1g}"
        lines.append(f"VERIFIED: shipped {h}d {r['model']} → score {r['score']:.10f} vs stored {r['stored']:.10f}, |diff| {r['diff']:.1g}, n {r['n']}/{r['n_stored']}, {extra}")
    be = ctrl_boot_equivalence(D, out)
    for k, r in be.items():
        lines.append(f"VERIFIED: bootstrap {k} → CI [{r['ci'][0]:.6f}, {r['ci'][1]:.6f}] vs stored [{r['stored'][0]:.6f}, {r['stored'][1]:.6f}], max |diff| {r['diff']:.1g}")
    # 2 look-ahead, every model + the shipped rows
    models = {m: C.from_module(mods[m]) for m in ids}
    for h in C.HZ: models.setdefault(f"SHIPPED_{h}d", shipped_as_model(h))
    la = ctrl_lookahead(D, models, C.LA_DATES, "honest"); worst, per, ncmp = la["worst"], la["per"], la["comparisons"]
    vac = sorted(m for m in models if not la["defined"].get(m))
    out["lookahead"] = dict(max_diff=worst, comparisons=ncmp, both_defined=sum(la["defined"].values()), vacuous_models=vac,
                            per_model={k: dict(max_diff=v[0], at=v[1], both_defined=la["defined"].get(k, 0)) for k, v in per.items()})
    lines.append(f"VERIFIED: look-ahead → max |diff| {worst:.3g} over {len(models)} models x {len(C.HZ)} lengths x 6 dates ({ncmp} comparisons, "
                 f"{sum(la['defined'].values())} with both forecasts defined; models never defined at a cut date: {', '.join(vac) or 'none'})")
    co = ctrl_cache_order(D, models, extra_t); out["cache_order"] = co
    lines.append(f"VERIFIED: cache isolation (fresh data object, models in reverse order) → max |diff| {co['max_diff']:.3g} over {co['compared']} points; "
                 f"differing models: {', '.join(co['differing']) or 'none'}; planted shared key flagged: {co['planted_flagged']}")
    # 3 injected leaks (each must make the look-ahead check fail)
    leaks = {}
    mrp = mods.get("REALIZED_PRICE") or C.load_model("REALIZED_PRICE")
    L1 = C.Model("LEAK_BANCHOR", dict(id="LEAK_BANCHOR"), C.b_anchor("LEAK_BANCHOR", mrp.anchor, leak=True))
    leaks["B-anchor m_t on the full sample (REALIZED_PRICE)"] = ctrl_lookahead(D, {"x": L1}, C.LA_DATES, "leak", hs=[1, 7, 30, 90, 180, 365])
    rw = rw_model()
    L2 = C.Model("LEAK_BAND", dict(id="LEAK_BAND"), lambda DD, t, h: float(DD.y[t]), band_kind="own",
                 band_fn=lambda DD, t, h, leak=False: C.band_rule(DD, rw, t, h, leak=True) if h in C.NEAR else None)
    leaks["band z pool including u + h > t (RW_VOL)"] = ctrl_lookahead(D, {"x": L2}, C.LA_DATES, "leak", hs=C.NEAR)
    mmv = mods.get("MVRV") or C.load_model("MVRV")
    L3 = C.Model("LEAK_BSIGNAL", dict(id="LEAK_BSIGNAL"), C.b_signal("LEAK_BSIGNAL", mmv.signal, leak=True))
    leaks["B-signal OLS on all pairs (MVRV)"] = ctrl_lookahead(D, {"x": L3}, C.LA_DATES, "leak", hs=[1, 7, 30, 90, 180, 365])
    mm2 = mods.get("M2") or C.load_model("M2")
    Dnl = C.ZD(no_lag=True)
    L4 = C.from_module(mm2)
    leaks["series read without its avail lag (M2, FRED month+2)"] = ctrl_lookahead(Dnl, {"x": L4}, C.LA_DATES, "leak",
                                                                                   Dmaker=lambda c: C.ZD(cut=c, no_lag=True), hs=[1, 7, 30, 90, 180, 365])
    # two extra positive controls (beyond PROTOCOL § 9's four): an A-wf fit on the full sample, and a nonlinear (memoised) fit
    # reading one day past its origin — proves the content-keyed fit memo cannot hide a leak
    L5 = C.Model("LEAK_AWF", dict(id="LEAK_AWF"), lambda DD, t, h: core.trend_at(DD.D, *DD.D.fit(DD.last), t, h))
    leaks["extra: A-wf refit on the full sample (C_LINE form)"] = ctrl_lookahead(D, {"x": L5}, C.LA_DATES, "leak", hs=[180, 365, 1826])
    L6 = C.Model("LEAK_MEMO", dict(id="LEAK_MEMO"),
                 lambda DD, t, h: (lambda ab: ab[0] + ab[1] * math.log10(DD.dsg[t] + h))(C.qr_fit(DD.X[:t + 2], DD.y[:t + 2], 0.5)))
    leaks["extra: memoised quantile fit reads day t+1 (PLANC_T1 form)"] = ctrl_lookahead(D, {"x": L6}, C.LA_DATES, "leak", hs=[180])
    mg = mods.get("GARCH_11_T") or C.load_model("GARCH_11_T")
    L7 = C.Model("LEAK_OWN_RANGE", dict(id="LEAK_OWN_RANGE"), mg.fn, band_kind="own", band_fn=lambda DD, t, h, leak=False: mg.band(DD, t, h, leak=True))
    leaks["extra: a model's own range reads day t+1 (GARCH_11_T, Amendment A3)"] = ctrl_lookahead(D, {"x": L7}, C.LA_DATES, "leak", hs=C.NEAR)
    out["leaks"] = {k: dict(max_diff=v["worst"], max_finite_diff=v["finite"], definedness_mismatches=v["mismatches"],
                            fails_as_required=bool(v["worst"] > 0), at=v["per"]["x"][1] if v["per"] else None) for k, v in leaks.items()}
    for k, v in leaks.items():
        lines.append(f"VERIFIED: leak {k} → look-ahead max finite |diff| {v['finite']:.3g}, {v['mismatches']} defined-vs-undefined mismatches "
                     f"({'check FAILS, as required' if v['worst'] > 0 else 'NOT DETECTED'})")
    # 4 R pools
    Rm = {m: models[m] for m in ("R1", "R2") if m in models}
    rp = ctrl_r_pool(D, Rm); out["r_pool"] = rp
    lines.append(f"VERIFIED: R-pool assert → {rp['checked']} pools checked, max(max(u) + h - t) = {rp['max_excess']} "
                 f"({'PASS' if rp['passed'] else ('NOT RUN: no R model loaded' if not rp['checked'] else 'FAIL')}); leaked pool raises: {rp['leaked_pool_raises']}")
    # 5 planted gate controls
    pl = ctrl_planted(D, out)
    for h, r in pl.items():
        o, c = r["rows"]
        lines.append(f"VERIFIED: planted {h}d → ORACLE {o['bin']} ({o['status']}, diff {o.get('diff', float('nan')):.4f}) · COPY {c['bin']} "
                     f"(diff {c.get('diff', float('nan')):.1g}, CI [{c['ci90'][0]:.1g}, {c['ci90'][1]:.1g}]) · reality-check p {r['p'] if r['p'] is not None else 'n/a'}")
    # 6 checks
    ck = ctrl_checks(D, mods, out)
    for m, r in ck.items():
        if r.get("value") is not None:
            v = r["value"]; vs = v if isinstance(v, str) else f"{v:.6g}"
            lab = "check" if r["role"] == "reimplementation check" else "data-match diagnostic (A-fixed; forecast uses the published coefficients)"
            lines.append(f"VERIFIED: {lab} {m} → {vs} vs published {r['published']} (tol {r['tolerance']}, fit end {r['fit_end']}) "
                         f"{'PASS' if r['passed'] else 'FAIL'}{' (secondary source)' if r['secondary'] else ''}")
    cf = ctrl_checks_file(mods, out)
    pt = ctrl_partition(out); pc = pt["counts"]
    lines.append(f"VERIFIED: first-search partition → {pt['rows']} rows: registered {pc['registered']} · untestable {pc['untestable']} · "
                 f"mapped {pc['mapped']} · shipped baseline {pc['shipped_baseline']} · own (excluded) {pc['own']}; "
                 f"{len(pt['problems'])} problem(s){' (' + '; '.join(pt['problems'][:4]) + ')' if pt['problems'] else ''}; "
                 f"perturbed copy flagged: {pt['perturbed_copy_flagged']}")
    lines.append(f"VERIFIED: checks.json vs model files → {cf['compared']} stated figures compared, {len(cf['mismatched'])} mismatched"
                 f"{' (' + ', '.join(cf['mismatched']) + ')' if cf['mismatched'] else ''}, {len(cf['in_checks_json_only'])} only in checks.json; "
                 f"perturbed copy flagged: {cf['perturbed_copy_flagged']}")
    # 7 the hard stop (Amendment A3 (g)): a failed control ends the run here, before any rival is scored
    bad, hit, tried = ctrl_stop(sr=sr, be=be, la=la, co=co, leaks=leaks, rp=rp, pl=pl); out["stop"] = dict(failed=bad, broken_copies_that_stop=hit, broken_copies=tried)
    lines.append(f"VERIFIED: hard stop → {len(bad)} control(s) failed; {hit} of {tried} broken copies stop the run")
    if bad or hit != tried:
        for l in lines: log(l)
        log(f"STOPPED before scoring (Amendment A3 (g)): {'; '.join(bad) or 'the stop itself does not work'}"); sys.exit(3)
    # descriptive outputs
    out["bears"] = C.bear_table(D)
    out["r2_forward"] = r2_forward(D, models.get("R2"))
    out["y20_listing"] = y20_listing(D, {m: models[m] for m in ids})
    out["untestable"] = json.load(open(UNTESTABLE_JSON)) if os.path.exists(UNTESTABLE_JSON) else None
    out["entries"] = []
    for m in ids:
        me = mods[m].META; c = ck.get(m, {})
        out["entries"].append(dict(id=m, name=me["name"], family=me["family"], rule=me["rule"], kin=me["kin"], ours=me["ours"],
                                   published=me["published"], status=me["status"], model_sha=shas[m], registered=registered_now(m, hs),
                                   batch=next((i for i, b in enumerate((BATCH1, BATCH2, BATCH3, BATCH4), 1) if m in b), None),
                                   check_value=c.get("value"), check_passed=c.get("passed"), check_role=c.get("role"),
                                   lookahead_max_diff=per.get(m, (None,))[0]))
    scoring = not (a.phase1 or a.controls)
    model_lines = []
    out["lengths"] = {}
    if scoring:
        out["meta"]["phase"] = "scoring"
        rivals = {m: models[m] for m in ids}
        cps = {m: (lambda m=m: fc_cache_path(m, shas[m], hs, ds)) for m in ids}
        revs = {}
        for l in reg_lines(): revs.setdefault(l["id"], {})[l["model_sha"]] = l["revision"]
        earlier = {m: [(rv, fc_cache_path(m, ms, hs, ds)) for ms, rv in sorted(revs.get(m, {}).items(), key=lambda kv: kv[1]) if ms != shas[m]]
                   for m in ids}
        changed = set()
        for h in C.HZ:
            blk, new = score_length(D, h, rivals, ck, cps, earlier=earlier); changed |= set(new)
            for r in blk["rows"]:
                if r["id"] in shas: r["revision"] = revs.get(r["id"], {}).get(shas[r["id"]]); r["revisions"] = len(revs.get(r["id"], {}))
            blk["rows"].insert(0, dict(id="SHIPPED_" + C.SHIPPED[h], family="control", status="control row", score=sr[h]["score"], n=sr[h]["n"]))
            out["lengths"][str(h)] = blk
        for m in [x for x in ids if x in changed]:
            parts = []
            for h in C.HZ:
                r = next((x for x in out["lengths"][str(h)]["rows"] if x["id"] == m), None)
                if r and r.get("score") is not None:
                    parts.append(f"{h}:{r['score']:.4f}/{r['shipped_score']:.4f} {r['bin']}{'*' if r.get('counted') else ''}")
            la = per.get(m, (None,))[0]
            model_lines.append(f"  {m:<24} look-ahead {'PASS' if la == 0 else 'FAIL'} · " + (" · ".join(parts) or "no scoreable length"))
    else:
        for h in C.HZ:
            rows = [dict(id="SHIPPED_" + C.SHIPPED[h], family="control", status="control row", score=sr[h]["score"], n=sr[h]["n"])]
            rows += pl[h]["rows"]
            rows += [dict(id=m, kin=mods[m].META["kin"], family=mods[m].META["family"], ours=h in mods[m].META["ours"],
                          status="registered; not scored (phase 1)") for m in ids]
            out["lengths"][str(h)] = dict(shipped=C.SHIPPED[h], window=C.primary(h), rows=rows, counts=None, denominator=None,
                                         reality_check_p_planted=pl[h]["p"])
        for e in out["entries"]:
            la = e["lookahead_max_diff"]
            model_lines.append(f"  {e['id']:<24} {e['family']}/{e['rule']:<8} kin {e['kin']:<10} look-ahead {('-' if la is None else f'{la:.2g}'):>6} · "
                               f"check {('None' if e['check_value'] is None else ('PASS' if e['check_passed'] else 'FAIL'))}"
                               f"{'' if e['status'] == 'implemented' else ' · ' + e['status'][:70]}")
    out["meta"]["runtime_s"] = round(time.time() - T_START, 1)
    # save fit cache (official: one file per model, keyed by model sha + harness sha + data sha)
    os.makedirs(CACHE, exist_ok=True)
    if a.dev_fits:
        json.dump(C._MEMO, open(a.dev_fits, "w"))
    else:
        for m in ids:
            used = C._USED.get(m)
            if not used: continue
            json.dump(dict(model=m, model_sha=shas[m], harness_sha=hs, data_sha=ds, fits={k: C._MEMO[k] for k in sorted(used)}),
                      open(fit_cache_path(m, shas[m], hs, ds), "w"))
    json.dump(out, open(OUT_JSON, "w"), indent=1, sort_keys=True, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    write_md(out)
    # console (PROTOCOL § 11): control lines, one line per new/changed model, totals
    for l in lines: log(l)
    for l in model_lines: log(l)
    npass = sum(1 for r in ck.values() if r.get("passed")); nck = sum(1 for r in ck.values() if r.get("value") is not None)
    y = out["y20_listing"]["rows"]; ut = out["untestable"] or {}
    log(f"  report-only: {sum(r['usd'] is not None for r in y)}/{len(y)} A-family values at {Y20} d ({out['y20_listing']['target']}) · "
        f"untestable listed {len(ut.get('untestable', []))} · mapped to existing entries {len(ut.get('mapped_to_existing', []))}")
    log(f"TOTALS: {len(ids)} entries · registered {sum(e['registered'] for e in out['entries'])} · checks {npass}/{nck} pass · "
        f"look-ahead max {worst:.3g} · leaks detected {sum(v['fails_as_required'] for v in out['leaks'].values())}/{len(out['leaks'])} · runtime {out['meta']['runtime_s']}s")
    if scoring:
        for h in C.HZ:
            b = out["lengths"][str(h)]; c = b["counts"]
            log(f"  {h}d counted {b['denominator']['models']} (kin {b['denominator']['kin']}) · lower {len(c['lower']['models'])} · tied "
                f"{len(c['tied']['models'])} · worse {len(c['clearly worse']['models'])} · reality-check p {b['reality_check_p']}")


def fmt(v, p=4):
    if v is None: return "-"
    if isinstance(v, float): return f"{v:.{p}f}"
    return str(v)


def write_md(out):
    m = out["meta"]; L = []
    L.append("# Model zoo — generated results (do not edit; run.py writes this file)\n")
    L.append(f"Phase {m['phase']} · harness `{m['harness_sha'][:12]}` · data `{m['data_sha'][:12]}` · data end {m['data_end']} · made {m['made_utc']}\n")
    L.append("## Controls\n")
    L.append("| control | result |\n|---|---|")
    for h, r in out["shipped_reproduction"].items():
        L.append(f"| shipped {h} d {r['model']} | score {r['score']:.10f} vs stored {r['stored']:.10f}, diff {r['diff']:.1g}, n {r['n']} |")
    for k, r in out["bootstrap_equivalence"].items():
        L.append(f"| bootstrap {k} | CI [{r['ci'][0]:.6f}, {r['ci'][1]:.6f}] vs stored [{r['stored'][0]:.6f}, {r['stored'][1]:.6f}] |")
    L.append(f"| look-ahead (6 dates, every model) | max diff {out['lookahead']['max_diff']:.3g} over {out['lookahead']['comparisons']} comparisons |")
    co = out.get("cache_order")
    if co: L.append(f"| cache isolation (fresh data, reverse order) | max diff {co['max_diff']:.3g} over {co['compared']} points; planted shared key flagged: {co['planted_flagged']} |")
    cf = out.get("checks_file")
    if cf: L.append(f"| checks.json vs model files | {cf['compared']} figures, {len(cf['mismatched'])} mismatched; perturbed copy flagged: {cf['perturbed_copy_flagged']} |")
    for k, v in out["leaks"].items(): L.append(f"| leak: {k} | max diff {v['max_diff']:.3g} — {'detected' if v['fails_as_required'] else 'NOT detected'} |")
    rp = out["r_pool"]; L.append(f"| R pools max(u)+h <= t | {rp['checked']} pools, max excess {rp['max_excess']}, {'pass' if rp['passed'] else 'FAIL'} |")
    L.append("\n## Planted gate controls (ORACLE must be lower with p < 0.05 at decidable lengths; COPY must be tied)\n")
    L.append("| h | shipped score | ORACLE bin | ORACLE status | COPY bin | COPY diff | reality-check p |\n|---|---|---|---|---|---|---|")
    for h, r in out["planted"].items():
        o, c = r["rows"]
        L.append(f"| {h} | {fmt(r['shipped_score'])} | {o['bin']} | {o['status']} | {c['bin']} | {fmt(c.get('diff'), 6)} | {fmt(r['p'])} |")
    if m["phase"] == "scoring":
        for h, b in out["lengths"].items():
            L.append(f"\n## {h} d — shipped {b['shipped']} ({b['window']}, {b['n_origins']} origins, score {fmt(b['shipped_score'])}) · "
                     f"counted {b['denominator']['models']} models / {b['denominator']['kin']} kin · reality-check p {fmt(b['reality_check_p'])}\n")
            L.append("| id | rev | kin | fam | n | start | eff blocks | score | shipped | diff | 90% CI | bin | miss x | bias x | coverage | counted / shown because |")
            L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
            for r in b["rows"]:
                for e in r.get("earlier_revisions") or []:
                    L.append(f"| {r['id']} (earlier) | {e['revision']} | | | {e['n']} | | | {fmt(e['score'])} | {fmt(e['shipped_score'])} | | | | | | | earlier revision |")
                ci = r.get("ci90"); cis = "-" if not ci else f"[{ci[0]:.4f}, {ci[1]:.4f}]"
                L.append(f"| {r['id']} | {r.get('revision', '-')}/{r.get('revisions', '-')} | {r.get('kin', '-')} | {r.get('family', '-')} | {r.get('n', '-')} | {r.get('start', '-')} | "
                         f"{r.get('eff_blocks', '-')} | {fmt(r.get('score'))} | {fmt(r.get('shipped_score'))} | {fmt(r.get('diff'))} | {cis} | {r.get('bin', '-')} | "
                         f"{fmt(r.get('point_miss'), 3)} | {fmt(r.get('bias'), 3)} | {fmt(r.get('coverage'), 3)} | "
                         f"{'counted' if r.get('counted') else (r.get('shown_because') or r.get('status', '-'))} |")
    L.append("\n## Registry (batches 1-4)\n")
    L.append("A-fixed rows forecast with the author's published coefficients; their check column is a data-match diagnostic (does our "
             "data give the author's fit?), not a test of the reimplementation.\n")
    L.append("| id | batch | family / rule | kin | ours | published | check value | check | look-ahead | status |\n|---|---|---|---|---|---|---|---|---|---|")
    for e in out["entries"]:
        cv = e["check_value"]; cvs = "-" if cv is None else (cv if isinstance(cv, str) else f"{cv:.6g}")
        cks = "-" if e["check_passed"] is None else ("pass" if e["check_passed"] else "FAIL")
        if e["check_passed"] is not None and e["rule"] == "A-fixed": cks += " (data-match)"
        L.append(f"| {e['id']} | {e.get('batch') or '-'} | {e['family']} / {e['rule']} | {e['kin']} | {','.join(map(str, e['ours'])) or '-'} | {e['published']} | {cvs} | "
                 f"{cks} | {fmt(e['lookahead_max_diff'], 3)} | {e['status']} |")
    ut = out.get("untestable")
    if ut:
        L.append(f"\n## Listed but untestable on free data ({len(ut['untestable'])}; part of the page denominator)\n")
        L.append("| id | name | reason |\n|---|---|---|")
        for r in ut["untestable"]: L.append(f"| {r['id']} | {r['name']} | {r['reason']} |")
        L.append(f"\n## Found again, already judged untestable in the first search ({len(ut['already_listed_untestable'])}; counted there, not again)\n")
        L.append("| id | reason |\n|---|---|")
        for r in ut["already_listed_untestable"]: L.append(f"| {r['id']} | {r['reason']} |")
        L.append(f"\n## Found again, the same as a registered entry ({len(ut['mapped_to_existing'])}; no new registration)\n")
        L.append("| name found | registered entry | note |\n|---|---|---|")
        for r in ut["mapped_to_existing"]: L.append(f"| {r['id']} | {r['maps_to']} | {r['note']} |")
    y = out.get("y20_listing")
    if y:
        L.append(f"\n## What other models say for {y['target']} ({y['days']} days after the data end; report-only, never scored)\n")
        L.append(f"{y['note']}.\n")
        L.append("| id | rule | kin | price (USD) | note |\n|---|---|---|---|---|")
        for r in y["rows"]:
            usd = "-" if r["usd"] is None else f"{r['usd']:,.0f}"
            L.append(f"| {r['id']}{' (ours at 5-10 y)' if r['ours_long'] else ''} | {r['rule']} | {r['kin']} | {usd} | {r['note']} |")
    L.append("\n## Realized-price bears (days with MVRV < 1; spells < 120 days apart joined)\n")
    L.append("| first | last | days | spells | 18th day | x after 90 d | 180 d | 365 d |\n|---|---|---|---|---|---|---|---|")
    for b in out["bears"]:
        mu = b["mult"]; L.append(f"| {b['first']} | {b['last']} | {b['days']} | {'+'.join(map(str, b['spells']))} | {b['day18'] or '-'} | "
                                 f"{fmt(mu[90], 2)} | {fmt(mu[180], 2)} | {fmt(mu[365], 2)} |")
    L.append("\n## R2 forward forecasts from the data end (checked when they mature)\n")
    L.append("| origin | h | target | regime | low | point | high |\n|---|---|---|---|---|---|---|")
    for r in out["r2_forward"]:
        L.append(f"| {r['origin']} | {r['h']} | {r['target']} | {r['regime']} | {fmt(r['low_usd'], 0)} | {fmt(r['point_usd'], 0)} | {fmt(r['high_usd'], 0)} |")
    open(OUT_MD, "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
