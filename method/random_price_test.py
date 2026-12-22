"""random_price_test.py: would a price with NO pull back to the trend line hand our long-range methods a lead this big?

Rules written December 21, 2026, before the first run:
  - The simulated price keeps bitcoin's own fading growth (the power-law line on block height, fitted to all data) and the real
    size of every daily move around that line. The direction of each 30-day block of moves is flipped by a fair coin. So drops and
    rallies last, nothing pulls the price back to the line, and the four-year cycle is gone (so a lead can come from the pull or the echo).
  - Each simulated price goes through the same weekly tests as the real one: 180 and 365 days (blend: pull + echo) and
    1,826 days (the line itself) from July 10, 2016; 3,652 days (the line itself) from January 6, 2013.
  - Lead = median miss (log10) of a comparison minus the median miss of our method. Comparison A: price stays put. Comparison B: the
    line's growth added to today's price, with no pull (this isolates the pull).
  - p = share of simulated prices with a lead at least as large as the real one.
  - Added after the first run: at 180 and 365 days our method was picked from several. So each simulated price also gets to pick the
    best of 8 (calendar or block-height line; line, pull, echo or blend; six of them were in the page's own pick of nine), and "p, best of 8" compares that best lead with ours.
  - Controls: no flips must return the real scores exactly; prices built with a real pull (deviations halve in a year) show whether
    this test can see a pull at all.
Usage: python3 random_price_test.py [paths=1000] [workers=5]     (needs zoo/)
"""
import sys, os, json, math, copy, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
import near_update as N   # noqa: E402  (puts zoo/ on the path)
import common as C        # noqa: E402
import numpy as np        # noqa: E402

LEN = ((180, "W16"), (365, "W16"), (1826, "W16"), (3652, "W13")); BLOCK, SEED, HALF = 30, 20261221, 365
_D = [None]


def data():
    if _D[0] is None: _D[0] = C.ZD()
    return _D[0]


def eight(D, t, h, blk):
    """The 8 candidates of the first 6-month and 1-year study: calendar and block-height versions of line, pull, echo and blend"""
    a, b = C.ols(D.X[:t + 1], D.y[:t + 1]); cal = dict(a=a, b=b); out = []
    for v, p in (("T0", cal), ("T2", blk)):
        pull, echo = C.forecasts(D, v, p, t, [h], "144")[h]; out += [C.g_fut(D, v, p, t, h, "144"), pull, echo if echo is not None else np.nan, (pull + echo) / 2 if echo is not None else np.nan]
    return out


def scores(D):
    """{h: (median miss of our method, of 'stays put', of 'growth, no pull')} plus R2 of the line fitted to the whole path"""
    out = {}
    for h, w in LEN:
        e, c = [], []
        for t in C.window_origins(D, w, h):
            p = C.t2_fit(D, t); g = p["a"] + p["b"] * D.H[t]; f = C.g_fut(D, "T2", p, t, h, "144"); m = C.b_ens(D, t, h) if h <= 365 else f; y = D.y[t + h]
            if m is None: continue
            if h <= 365: c.append([abs(v - y) for v in eight(D, t, h, p)])
            e.append((abs(m - y), abs(D.y[t] - y), abs(D.y[t] + f - g - y)))
        out[h] = [float(v) for v in np.median(np.array(e), axis=0)] + [len(e)] + ([[float(v) for v in np.nanmedian(np.array(c), axis=0)]] if c else [])
    p = C.t2_fit(D, D.last); r = D.y - (p["a"] + p["b"] * D.H); out["r2"] = float(1 - r.var() / D.y.var())
    return out


def path(D, seed, kind):
    """kind: same (no flips) | none (flips, no pull) | pull (flips, deviations halve in HALF days)"""
    p = C.t2_fit(D, D.last); g = p["a"] + p["b"] * D.H; x = D.y - g; e = np.diff(x); n = len(e); rng = np.random.default_rng([SEED, seed])
    s = np.ones(n) if kind == "same" else np.repeat(rng.choice([-1.0, 1.0], size=n // BLOCK + 2), BLOCK)[rng.integers(0, BLOCK):][:n]
    e = e * s
    if kind == "pull":
        k = 0.5 ** (1.0 / HALF); z = np.empty(n + 1); z[0] = x[0]
        for i in range(n): z[i + 1] = k * z[i] + e[i]
    else: z = x[0] + np.concatenate([[0.0], np.cumsum(e)])
    d = copy.copy(D); d.y = g + z; d.cache = {}
    return d


def one(a): return a[1], scores(path(data(), a[0], a[1]))


if __name__ == "__main__":
    import multiprocessing as mp
    A = [int(v) for v in sys.argv[1:]]; paths, workers = (A + [1000, 5][len(A):])[:2]; t0 = time.time(); D = data(); real = scores(D); same = scores(path(D, 0, "same"))
    diff = max(abs(a - b) for h, _ in LEN for a, b in zip(real[h][:4], same[h][:4])); assert diff < 1e-9, diff
    print(f"control, no flips: largest difference from the real scores {diff:.1e} · one pass {time.time() - t0:.1f} s", flush=True)
    jobs = [(i, "none") for i in range(paths)] + [(i, "pull") for i in range(paths // 5)]; got = {"none": [], "pull": []}
    with mp.get_context("spawn").Pool(workers) as P:
        for k, s in P.imap_unordered(one, jobs, chunksize=4): got[k].append(s)
    out = dict(paths=paths, block=BLOCK, r2_real=real["r2"], r2_random=[float(np.percentile([s["r2"] for s in got["none"]], q)) for q in (5, 50, 95)], lengths={})
    print(f"line's fit (R2): real {real['r2']:.3f}; random prices {out['r2_random'][1]:.3f} [{out['r2_random'][0]:.3f}, {out['r2_random'][2]:.3f}]")
    for h, _ in LEN:
        m, a, b, n = real[h][:4]; row = dict(n=n, miss=10 ** m, stays_put=10 ** a, growth_no_pull=10 ** b); print(f"{h:>5} d, {n} tests: miss ×{10 ** m:.2f}, stays put ×{10 ** a:.2f}, growth without pull ×{10 ** b:.2f}")
        for nm, j in (("stays_put", 1), ("growth_no_pull", 2)):
            L = real[h][j] - m; R = np.array([s[h][j] - s[h][0] for s in got["none"]]); Q = np.array([s[h][j] - s[h][0] for s in got["pull"]]); pv = float(np.mean(R >= L)); cut = float(np.percentile(R, 95))
            row["vs_" + nm] = dict(lead=L, p=pv, random_leads_share=float(np.mean(R > 0)), random_median=float(np.median(R)), random_95=cut, power=float(np.mean(Q >= cut)))
            print(f"        vs {nm:<15} lead {L:+.4f} · random prices: median {np.median(R):+.4f}, 95th {cut:+.4f}, our method ahead in {np.mean(R > 0):.0%} · p {pv:.4f} · sees a real 1-year pull {np.mean(Q >= cut):.0%} of the time")
            if h <= 365:
                B = np.array([s[h][j] - min(s[h][4]) for s in got["none"]]); row["vs_" + nm]["p_best_of_8"] = float(np.mean(B >= L)); print(f"        vs {nm:<15} p, best of 8: {np.mean(B >= L):.4f}")
        if h <= 365: print("        the 8 on the real price: " + " ".join(f"×{10 ** v:.2f}" for v in real[h][4])); row["eight"] = [10 ** v for v in real[h][4]]
        out["lengths"][str(h)] = row
    json.dump(out, open(os.path.join(HERE, "random_price_test.json"), "w"), indent=1); print(f"{time.time() - t0:.0f} s")
