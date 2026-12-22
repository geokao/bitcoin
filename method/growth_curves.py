"""growth_curves.py: three outside models tested after the first run, against the page's method at 1, 5 and 10 years.

gompertz, logistic   growth that levels off: log10 P = A + B g(C (t - D)), g = exp(-exp(-x)) or 1/(1 + exp(-x)), t = years since genesis.
                     Refitted by least squares at every test date on the prices known then. A power-law critique (QFILABS, "A good fit is
                     not a law", December 2026) shows they fit the past almost as well as a power law. Control: its published fit must
                     give the R2 it reports (0.951 logistic, 0.954 Gompertz) on our prices.
metcalfe             ln(market cap) = 1.51 + 1.69 ln(active addresses) (Wheatley, Sornette and others, Royal Society Open Science 2019).
                     Addresses held flat, scored only on test dates after publication (2019-06-05). Control: those coefficients must give the paper's
                     R2 of 0.95 on our data for its own dates, 2010-07-18 to 2018-02-26.
The first run listed that Metcalfe formula as "not stated". It is stated, so it is tested here.
Usage: python3 growth_curves.py <gompertz|logistic|metcalfe> <365|1826|3652>    (needs zoo/). Writes growth_curves-<model>-<length>.json
       python3 growth_curves.py    joins those files into growth_curves.json
"""
import sys, os, json, math, datetime as dt
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
import near_update as N   # noqa: E402  (puts zoo/ on the path)
import common as C        # noqa: E402
import numpy as np        # noqa: E402

G = {"gompertz": lambda x: np.exp(-np.exp(np.clip(-x, -50, 50))), "logistic": lambda x: 1 / (1 + np.exp(np.clip(-x, -50, 50)))}
PUB = {"gompertz": (-5.74, 10.85, .213, 0.0, .954), "logistic": (-6.00, 11.01, .253, 1.28, .951)}
CS, DS = np.exp(np.linspace(math.log(.02), math.log(1.6), 26)), np.linspace(-6, 14, 41)


def sse(k, c, d, t, y, full=False):
    g = G[k](c * (t - d)); gm, ym = g.mean(), y.mean(); u = g - gm; v = u @ u
    if v < 1e-12: return (1e9, 0.0, 0.0) if full else 1e9
    b = u @ (y - ym) / v; a = ym - b * gm; r = y - a - b * g
    return (float(r @ r), a, b) if full else float(r @ r)


def fit(k, t, y):
    from scipy.optimize import minimize
    ts, ys = t[::20], y[::20]; best = sorted((sse(k, c, d, ts, ys), c, d) for c in CS for d in DS)[:3]; out = []; lim = lambda p: (math.exp(min(max(p[0], -5), 2)), min(max(p[1], -15), 25))
    for _, c, d in best:
        r = minimize(lambda p: sse(k, *lim(p), ts, ys), [math.log(c), d], method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-7, maxiter=400)); q = lim(r.x); out.append(sse(k, *q, t, y, True) + q)
    return min(out)


def main(k, h):
    D = C.ZD(); T = D.dsg / 365.25; Y = np.asarray(D.y, float); o = C.window_origins(D, C.primary(h), h); row = dict(model=k, length=h); at = lambda f, t: f[1] + f[2] * float(G[k](np.array(f[3] * (t - f[4]))))
    if k in G:
        i, j = D.idx(dt.date(2010, 7, 18)), D.idx(dt.date(2026, 5, 23)) + 1; a, b, c, d, r2 = PUB[k]; r = Y[i:j] - a - b * G[k](c * (T[i:j] - d)); got = 1 - float(r @ r) / float(((Y[i:j] - Y[i:j].mean()) ** 2).sum()); assert abs(got - r2) < 6e-4, got
        E = np.array([at(fit(k, T[:t + 1], Y[:t + 1]), T[t] + h / 365.25) - Y[t + h] for t in o]); f = fit(k, T, Y); row.update(control_r2=got, today=10 ** at(f, T[-1] + h / 365.25), in_20_years=10 ** at(f, T[-1] + 7305 / 365.25), ceiling=10 ** (f[1] + f[2]))
    else:
        n = D.series("AdrActCnt"); cap = lambda t: (1.51 + 1.69 * math.log(n[t])) / math.log(10); i, j = D.idx(dt.date(2010, 7, 18)), D.idx(dt.date(2018, 2, 26)) + 1; m = np.log10(D.series("CapMrktCurUSD")[i:j]); r = m - np.array([cap(t) for t in range(i, j)]); got = 1 - float(r @ r) / float(((m - m.mean()) ** 2).sum()); assert abs(got - .95) < .01, got
        o = [t for t in o if D.days[t] > dt.date(2019, 6, 5)]; E = np.array([cap(t) - math.log10(C.supply_fut(D, t, h)) - Y[t + h] for t in o]); row.update(control_r2=got, today=10 ** (cap(D.last) - math.log10(C.supply_fut(D, D.last, h))))
    if len(o) < 52: print(f"{k} {h} d: only {len(o)} test dates"); return
    S = np.array([C.shipped_point(D, h, t) - Y[t + h] for t in o]); IX = C.master_draws(len(o), h); L, M = np.abs(E), np.abs(S); d = float(np.median(L) - np.median(M)); b = np.median(L[IX], axis=1) - np.median(M[IX], axis=1)
    row.update(n=len(o), miss=float(10 ** np.median(L)), page_miss=float(10 ** np.median(M)), diff=d, ci90=[float(np.percentile(b, 5)), float(np.percentile(b, 95))], too_low=float(np.mean(E < 0)))
    p = os.path.join(HERE, f"growth_curves-{k}-{h}.json"); json.dump(row, open(p, "w"), indent=1)
    print(f"{k} {h} d, {len(o)} tests: miss ×{row['miss']:.2f}, page ×{row['page_miss']:.2f}, difference {d:+.4f} [{row['ci90'][0]:+.4f}, {row['ci90'][1]:+.4f}], too low {row['too_low']:.0%} · control {got:.4g}" + f" · from today ${row['today']:,.0f}" + (f", in 20 years ${row['in_20_years']:,.0f}, ceiling ${row['ceiling']:,.0f}" if k in G else ""))


if __name__ == "__main__":
    if len(sys.argv) > 2: main(sys.argv[1], int(sys.argv[2]))
    else:
        rows = [json.load(open(os.path.join(HERE, f"growth_curves-{k}-{h}.json"))) for k in ("gompertz", "logistic", "metcalfe") for h in (365, 1826, 3652) if os.path.exists(os.path.join(HERE, f"growth_curves-{k}-{h}.json"))]
        if len(rows) < 8: sys.exit(f"{len(rows)} of 8 results found: run each model and length first. Nothing written.")
        json.dump(dict(data_end=str(C.ZD().days[-1]), rows=rows), open(os.path.join(HERE, "growth_curves.json"), "w"), indent=1); print(len(rows), "rows")
