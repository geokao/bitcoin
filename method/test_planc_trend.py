"""PlanC trend test (2026-11-25) — spec frozen in PREREG-planc-trend-2026-11-25.md.
T0 calendar OLS · T1 calendar median QR · T2 block-height OLS · T3 block-height median QR · T4 PlanC-style 5% block anchor + tanh decay.
Every fit uses data <= origin only (except the deliberate leak control). Run: python3 test_planc_trend.py [main|control|lookahead|leak|long|all]"""
import sys, os, json, math, datetime as dt, tempfile
import numpy as np
from scipy.optimize import linprog
from scipy import sparse
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core

MAIN = os.path.join(HERE, "data/coinmetrics-btc-2026-11-23.json")
CTRL = os.path.join(HERE, "data/coinmetrics-btc-2026-11-07.json")
OUT = os.path.join(HERE, "data/planc-trend")
HZ = [180, 365, 730, 1095, 1826]
LHZ = [1095, 1826, 2557, 3652]
VARS = ["T0", "T1", "T2", "T3", "T4"]
BLOCK = {"T2", "T3", "T4"}
RULES = ["144", "r365"]
CGRID = np.round(np.arange(1, 201) * 0.005, 6)
ALPHA = 1.25
SEED = 20261125
LA_DATES = ["2016-07-10", "2018-12-16", "2020-05-10", "2022-06-19", "2024-09-29"]


# ---------------- data ----------------
class Arr:
    def __init__(self, D):
        self.D = D
        self.y = np.array(D.y); self.X = np.array(D.X)
        self.hgt = np.array(D.height, float); self.H = np.log10(self.hgt)
        self.dsg = np.array([(d - core.GENESIS).days for d in D.days], float)
        self.last = len(D.days) - 1


_CACHE = {}
def get(path):
    if path not in _CACHE: _CACHE[path] = Arr(core.Data(path))
    return _CACHE[path]


def truncated(path, date):
    rows = json.load(open(path))
    rows["data"] = [r for r in rows["data"] if r["time"][:10] <= date]
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(rows, f); f.close()
    A = Arr(core.Data(f.name)); os.unlink(f.name); return A


# ---------------- fits ----------------
def qr(x, y, tau):
    N = len(x)
    A = sparse.hstack([sparse.csr_matrix(np.c_[np.ones(N), x]), sparse.eye(N), -sparse.eye(N)]).tocsr()
    c = np.r_[0, 0, tau * np.ones(N), (1 - tau) * np.ones(N)]
    r = linprog(c, A_eq=A, b_eq=y, bounds=[(None, None)] * 2 + [(0, None)] * (2 * N), method="highs")
    assert r.status == 0, r.message
    return float(r.x[0]), float(r.x[1])


def ols(x, y):
    m = len(x); sx, sy, sxx, sxy = x.sum(), y.sum(), (x * x).sum(), (x * y).sum()
    b = (m * sxy - sx * sy) / (m * sxx - sx * sx); return float((sy - b * sx) / m), float(b)


def S_of(hgt, c): return 1.0 - np.tanh(c * (hgt / 1e5) / 2.0) ** ALPHA


def fit_t4(A, t):
    b0, b1 = qr(A.H[:t + 1], A.y[:t + 1], 0.05)
    x = A.y[:t + 1] - (b0 + b1 * A.H[:t + 1]); h = A.hgt[:t + 1]
    S = 1.0 - np.tanh(np.outer(CGRID, h / 1e5) / 2.0) ** ALPHA          # (grid, N)
    z = np.median(x[None, :] / S, axis=1)
    loss = np.abs(x[None, :] - z[:, None] * S).sum(axis=1)
    j = int(np.argmin(loss))
    return dict(b0=b0, b1=b1, c=float(CGRID[j]), z=float(z[j]), edge=j in (0, len(CGRID) - 1))


def fit(A, v, t):
    """Trend parameters of variant v from indices 0..t only."""
    if v == "T0": a, n = A.D.fit(t); return dict(a=a, b=n)
    if v == "T1": a, b = qr(A.X[:t + 1], A.y[:t + 1], 0.5); return dict(a=a, b=b)
    if v == "T2": a, b = ols(A.H[:t + 1], A.y[:t + 1]); return dict(a=a, b=b)
    if v == "T3": a, b = qr(A.H[:t + 1], A.y[:t + 1], 0.5); return dict(a=a, b=b)
    if v == "T4": return fit_t4(A, t)


def _fit_job(args):
    path, v, t = args
    return (v, t, fit(get(path), v, t))


def fit_many(path, jobs):
    with ProcessPoolExecutor(8) as ex:
        return {(v, t): p for v, t, p in ex.map(_fit_job, [(path, v, t) for v, t in jobs], chunksize=4)}


# ---------------- trend lines ----------------
def g_in(A, v, p, t):
    if v in ("T0", "T1"): return p["a"] + p["b"] * A.X[:t + 1]
    if v in ("T2", "T3"): return p["a"] + p["b"] * A.H[:t + 1]
    return p["b0"] + p["b1"] * A.H[:t + 1] + p["z"] * S_of(A.hgt[:t + 1], p["c"])


def fut_height(A, t, s, rule):
    if rule == "144": return A.hgt[t] + 144.0 * s
    j = max(0, t - 365); return A.hgt[t] + s * (A.hgt[t] - A.hgt[j]) / 365.0


def g_fut(A, v, p, t, s, rule):
    if v == "T0": return core.trend_at(A.D, p["a"], p["b"], t, s)
    if v == "T1": return p["a"] + p["b"] * math.log10(A.dsg[t] + s)
    h = fut_height(A, t, s, rule)
    if v in ("T2", "T3"): return p["a"] + p["b"] * math.log10(h)
    return p["b0"] + p["b1"] * math.log10(h) + p["z"] * float(S_of(np.array([h]), p["c"])[0])


def forecasts(A, v, p, t, hz, rule):
    """{h: (pull, echo or None)} — f_revert / f_replay(damp=True) machinery on variant v's residuals."""
    e = A.y[:t + 1] - g_in(A, v, p, t); et = e[t]
    s0 = A.D.window_start(t); L = t - s0
    ep = core.epoch_bounds(A.D, t)
    if len(ep) < 2: k = 1.0
    else:
        amp = lambda b: float(e[b[0]:b[1]].max() - e[b[0]:b[1]].min())
        k = min(1.0, max(0.25, amp(ep[-1]) / amp(ep[-2])))
    out = {}
    for h in hz:
        a, b = e[:t + 1 - h], e[h:t + 1]; den = float(a @ a); rho = float(a @ b) / den if den else 0.0
        gf = g_fut(A, v, p, t, h, rule)
        pull = gf + et * rho
        echo = gf + et + k * (e[s0 + h] - e[s0]) if h <= L else None
        out[h] = (pull, echo)
    return out


# ---------------- scoring ----------------
def stats(errs, base=None, h=None, boot=True):
    """errs: list of (t, err) sorted by t; base: same-origin T0 list."""
    t_ = [t for t, _ in errs]; e = np.array([x for _, x in errs]); ae = np.abs(e)
    r = dict(n=len(e), miss=float(10 ** np.median(ae)), bias=float(10 ** np.median(e)), high=float((e > 0).mean()))
    if base is not None:
        bd = dict(base); assert [t for t, _ in base] == t_
        ab = np.abs(np.array([bd[t] for t in t_]))
        r["win"] = float((ae < ab).mean()); r["tie"] = float((ae == ab).mean())
        step = math.ceil(h / 7); idx = list(range(0, len(e), step))
        w = int((ae[idx] < ab[idx]).sum()); l = int((ae[idx] > ab[idx]).sum())
        r["nonov"] = [w, l, len(idx)]
        r["gap"] = float(np.median(ae) - np.median(ab))
        if boot and np.any(ae != ab):
            rng = np.random.default_rng(SEED); n = len(e); Lb = min(step, n)
            nb = math.ceil(n / Lb); starts = rng.integers(0, n - Lb + 1, size=(5000, nb))
            ix = (starts[:, :, None] + np.arange(Lb)[None, None, :]).reshape(5000, -1)[:, :n]
            d = np.median(ae[ix], axis=1) - np.median(ab[ix], axis=1)
            r["ci90"] = [float(np.percentile(d, 5)), float(np.percentile(d, 95))]
        else: r["ci90"] = [0.0, 0.0]
    return r


def run_walk(path, tag, fits=None, leak=False, rules=RULES, variants=VARS):
    A = get(path)
    T0i = A.D.idx(dt.date(2016, 7, 10)); origins = list(range(T0i, A.last, 7))
    if fits is None:
        if leak: fits = {(v, t): fit(A, v, A.last) for v in variants for t in [0]}
        else: fits = fit_many(path, [(v, t) for v in variants for t in origins])
    preds = {}; err = {}
    for v in variants:
        for rule in (rules if v in BLOCK else ["144"]):
            for t in origins:
                p = fits[(v, 0)] if leak else fits[(v, t)]
                fc = forecasts(A, v, p, t, HZ, rule)
                for h, (pu, ec) in fc.items():
                    preds[(v, rule, t, h)] = (pu, ec)
                    if t + h > A.last: continue
                    act = A.y[t + h]
                    err.setdefault((v, rule, "pull", h), []).append((t, pu - act))
                    if ec is not None:
                        err.setdefault((v, rule, "echo", h), []).append((t, ec - act))
                        err.setdefault((v, rule, "ens", h), []).append((t, (pu + ec) / 2 - act))
    # same-origin filter: for h <= 1095 pull is scored on the echo-defined origins (backtest.py)
    for key in list(err):
        v, rule, fam, h = key
        if fam == "pull" and (v, rule, "ens", h) in err:
            ok = {t for t, _ in err[(v, rule, "ens", h)]}; err[key] = [x for x in err[key] if x[0] in ok]
    for v in variants:
        if v not in BLOCK:
            for fam in ("pull", "echo", "ens"):
                for h in HZ:
                    if (v, "144", fam, h) in err: err[(v, "r365", fam, h)] = err[(v, "144", fam, h)]
    res = {}
    for (v, rule, fam, h), es in err.items():
        base = err.get(("T0", "144", fam, h))
        res[f"{v}|{rule}|{fam}|{h}"] = stats(es, base if v != "T0" else None, h)
    return A, origins, fits, preds, err, res


def fmt_x(v): return f"×{v:.2f}"


def table(res, fam, rule="144", variants=VARS, hz=HZ):
    lines = [f"| variant | " + " | ".join(f"{h}d" for h in hz) + " |", "|---|" + "---|" * len(hz)]
    for v in variants:
        cells = []
        for h in hz:
            r = res.get(f"{v}|{rule}|{fam}|{h}")
            if not r: cells.append("n/a"); continue
            c = f"{fmt_x(r['miss'])} b{r['bias']:.2f}"
            if "win" in r:
                w, l, k = r["nonov"]
                c += f" win {100*r['win']:.0f}% NO {w}–{l}/{k} CI[{r['ci90'][0]:+.3f},{r['ci90'][1]:+.3f}]"
            else: c += f" n={r['n']}"
            cells.append(c)
        lines.append(f"| {v} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def verdict(res, v):
    m = [res[f"{v}|144|ens|{h}"]["miss"] < res[f"T0|144|ens|{h}"]["miss"] for h in (365, 730, 1095)]
    nw = [res[f"{v}|144|ens|{h}"]["nonov"][0] > res[f"{v}|144|ens|{h}"]["nonov"][1] for h in (365, 730, 1095)]
    ci = [res[f"{v}|144|ens|{h}"]["ci90"][1] < 0 for h in (365, 730, 1095)]
    ok = all(m) and sum(nw) >= 2 and sum(ci) >= 1
    return ("adopted-worthy" if ok else "not adopted"), dict(beats=m, nonov_wins=nw, ci_excl=ci)


# ---------------- long-horizon bare lines ----------------
def run_long(path):
    A = get(path); t0 = next(i for i, d in enumerate(A.D.days) if d >= dt.date(2013, 1, 1))
    origins = list(range(t0, A.last + 1, 14))
    fits = fit_many(path, [(v, t) for v in VARS for t in origins if any(t + h <= A.last for h in LHZ)])
    out = {}
    for v in VARS:
        for rule in (RULES if v in BLOCK else ["144"]):
            for h in LHZ:
                E = [A.y[t + h] - g_fut(A, v, fits[(v, t)], t, h, rule) for t in origins if t + h <= A.last]
                if not E: continue
                E = np.array(E)
                out[f"{v}|{rule}|{h}"] = dict(n=len(E), act_over_pred=float(10 ** np.median(E)), miss=float(10 ** np.median(np.abs(E))),
                                              indep=1 + ((len(E) - 1) * 14) // h)
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    os.makedirs(OUT, exist_ok=True)
    if mode in ("control", "all"):
        _, _, _, _, _, rc = run_walk(CTRL, "ctrl", variants=["T0"], rules=["144"])
        print("POSITIVE CONTROL (11-07 file):")
        for fam in ("ens", "pull"):
            print(fam, [(h, rc[f'T0|144|{fam}|{h}']['n'], round(rc[f'T0|144|{fam}|{h}']['miss'], 4)) for h in (365, 730, 1095)])
        json.dump(rc, open(os.path.join(OUT, "control-T0-2026-11-07.json"), "w"), indent=1)
    if mode in ("main", "all", "lookahead"):
        A, origins, fits, preds, err, res = run_walk(MAIN, "main")
        json.dump({"data_last": str(A.D.days[A.last]), "origins": [str(A.D.days[t]) for t in origins], "stats": res,
                   "fits": {f"{v}|{A.D.days[t]}": p for (v, t), p in fits.items()},
                   "errors": {f"{v}|{r}|{f}|{h}": [(str(A.D.days[t]), e) for t, e in es] for (v, r, f, h), es in err.items()}},
                  open(os.path.join(OUT, "walkforward-2026-11-23.json"), "w"))
        print("data last", A.D.days[A.last], "origins", len(origins))
        print("counts", {h: res[f"T0|144|ens|{h}"]["n"] if f"T0|144|ens|{h}" in res else None for h in HZ}, "pull5y", res["T0|144|pull|1826"]["n"])
        t4edge = sum(p["edge"] for (v, t), p in fits.items() if v == "T4"); print("T4 c at grid edge:", t4edge, "of", len(origins))
        for fam in ("ens", "pull"):
            print(f"\n## {fam} (144/day)\n" + table(res, fam))
            print(f"\n## {fam} (r365 sensitivity)\n" + table(res, fam, "r365", ["T2", "T3", "T4"]))
        for v in VARS[1:]: print(v, verdict(res, v))
        # look-ahead control
        mx = 0.0; ncmp = 0; patt = True
        for ds in LA_DATES:
            B = truncated(MAIN, ds); t = B.last; assert A.D.days[t] == B.D.days[t] == dt.date.fromisoformat(ds)
            for v in VARS:
                p = fit(B, v, t)
                for rule in (RULES if v in BLOCK else ["144"]):
                    fc = forecasts(B, v, p, t, HZ, rule)
                    for h in HZ:
                        a1, a2 = fc[h], preds[(v, rule, t, h)]
                        patt &= (a1[1] is None) == (a2[1] is None)
                        mx = max(mx, abs(a1[0] - a2[0])); ncmp += 1
                        if a1[1] is not None and a2[1] is not None: mx = max(mx, abs(a1[1] - a2[1])); ncmp += 1
        print(f"LOOKAHEAD: {ncmp} comparisons, max |diff| {mx}, same-unavailable {patt}")
        json.dump({"comparisons": ncmp, "max_abs_diff": mx, "same_pattern": patt, "dates": LA_DATES},
                  open(os.path.join(OUT, "lookahead.json"), "w"))
    if mode in ("leak", "all"):
        _, _, _, _, _, rl = run_walk(MAIN, "leak", leak=True, rules=["144"])
        print("LEAK (full-data trend fits):")
        for v in VARS: print(v, [(h, round(rl[f'{v}|144|ens|{h}']['miss'], 3)) for h in (365, 730, 1095)])
        json.dump(rl, open(os.path.join(OUT, "leak.json"), "w"), indent=1)
    if mode in ("long", "all"):
        lo = run_long(MAIN); json.dump(lo, open(os.path.join(OUT, "long-horizon.json"), "w"), indent=1)
        print("LONG HORIZON (origins 2013-01-01 /14d): median actual/predicted (miss)")
        for v in VARS:
            for rule in (RULES if v in BLOCK else ["144"]):
                print(v, rule, [(h, lo[f'{v}|{rule}|{h}']['n'], round(lo[f'{v}|{rule}|{h}']['act_over_pred'], 2), round(lo[f'{v}|{rule}|{h}']['miss'], 2)) for h in LHZ if f'{v}|{rule}|{h}' in lo])
    if mode in ("sanity", "all"):
        A = get(MAIN); p = fit_t4(A, A.last)
        below = float((A.y < p["b0"] + p["b1"] * A.H).mean())
        print("SANITY full-data T4:", p, "share under 5% line", round(below, 4), "| PlanC b0 -29.445 b1 5.722 c 0.1968")
        json.dump(dict(p, share_below=below), open(os.path.join(OUT, "sanity.json"), "w"), indent=1)
