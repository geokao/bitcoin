"""Can the ranges be tighter and still true? (asked December 21, 2026). Written before any version below was scored.

A. The 80% range at 6 months and 1 year. The middle (B-ENS) stays. Known before writing this: at 1 year the price ended below the range in
   85 of 411 tests and never above it. Twelve versions = which past errors x sizing x shape:
     errors   2016 = finished errors of weekly test dates since 2016-07-10 (today's rule) | 2013 = since 2013-01-06 | 4y = test dates in the last 1,461 days
     sizing   plain | vol = each error divided by the average daily swing of the year before it, times that of today
     shape    tails = 10th to 90th percentile (today's rule) | short = the narrowest stretch holding 80% of the errors
   Score: mean 80% interval score on the weekly test dates every version can be scored on (52 or more finished errors each).
   A version replaces today's when: lower score; lower on the later half too; held in 75% to 85% of the tests; and p < 0.05 in the luck
   test of challenge_gate.py with all twelve versions in the pool. If several pass, the lowest score wins, per length.
B. The middle half. At every length, the same recipe as the page's range with the 25th and 75th percentiles in place of the 10th and
   90th. No version is chosen, so nothing can be tuned. Report how often it held in past tests (goal: 45% to 55%) and its width now.

Usage: python3 range_test.py        (about a minute; writes range_test.json)
"""
import sys, os, json, math, datetime as dt, multiprocessing as mp
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import challenge_gate as G   # noqa: E402
C, R, N, np = G.C, G.R, G.N, G.np
ERR, SIZE, SHAPE = ("2016", "2013", "4y"), ("plain", "vol"), ("tails", "short")


def slow_vol(D):
    r = np.diff(np.asarray(D.y, float), prepend=np.nan); out = np.full(len(r), np.nan); c = np.cumsum(np.where(np.isfinite(r), r * r, 0.0))
    out[366:] = np.sqrt((c[366:] - c[1:-365]) / 365); return out


def ends(p, share, shape):
    p = np.sort(p); n = len(p); a = (1 - share) / 2
    if shape == "tails": return p[int(a * (n - 1))], p[int((1 - a) * (n - 1))]
    k = int(math.ceil(share * n)); w = p[k - 1:] - p[:n - k + 1]; i = int(np.argmin(w)); return p[i], p[i + k - 1]


def long_parts(D, h):
    g = np.arange(D.idx(dt.date(2013, 1, 6)), D.last + 1, 7); f = np.array([np.nan if (v := C.shipped_point(D, h, int(t))) is None else v for t in g]); y = np.asarray(D.y, float)
    e = np.full(len(g), np.nan); ok = g + h <= D.last; e[ok] = y[g[ok] + h] - f[ok]; return g, f, e, slow_vol(D)


def rng(D, h, parts, t, v, share, leak=False):
    g, f, e, s = parts; er, size, shape = v; i = int(np.where(g == t)[0][0]) if t in g else None; mid = f[i] if i is not None else C.shipped_point(D, h, t)
    m = np.isfinite(e) & ((g <= t) if leak else (g + h <= t)) & (g >= (D.idx(dt.date(2016, 7, 10)) if er == "2016" else t - 1461 if er == "4y" else 0))
    p = e[m] / (s[g[m]] if size == "vol" else 1.0); p = p[np.isfinite(p)]
    if len(p) < 52 or mid is None or not np.isfinite(mid): return None
    a, b = ends(p, share, shape); k = s[t] if size == "vol" else 1.0; return mid + a * k, mid + b * k


def run_long(h):
    D = C.ZD(); P = long_parts(D, h); V = [(a, b, c) for a in ERR for b in SIZE for c in SHAPE]; y = np.asarray(D.y, float); o = R.origins_for(D, "W16", h); T = {}
    for v in V:
        r = [rng(D, h, P, t, v, .8) for t in o]; T[v] = np.array([[np.nan] * 4 if b is None else [C.winkler(b[0], b[1], y[t + h]), y[t + h] < b[0], y[t + h] > b[1], b[1] - b[0]] for t, b in zip(o, r)], float)
    m = np.all([np.isfinite(T[v][:, 0]) for v in V], axis=0); n = int(m.sum()); base = T[V[0]][m, 0]; late = np.arange(n) >= n // 2; IX = C.master_draws(n, h); L = {}; rows = []
    for v in V: I, b = G.leads(T[v][m, 0], base, IX, h) if h in C.NEAR else (float((base - T[v][m, 0]).mean()), (base[IX] - T[v][m, 0][IX]).mean(axis=1)); L[v] = (I, b, float(np.std(b)))
    floor = -math.sqrt(2 * math.log(math.log(n))); top = np.max([(b - I) / s for v, (I, b, s) in L.items() if s > 1e-12 and I / s >= floor] or [np.zeros(len(IX))], axis=0)
    for v in V:
        x = T[v][m]; I, b, s = L[v]; now = rng(D, h, P, D.last, v, .8); p = 1.0 if I <= 0 or s < 1e-12 else float(np.mean(top >= I / s))
        rows.append(dict(version=" ".join(v), score=float(x[:, 0].mean()), later=float(x[late, 0].mean()), held=float(1 - x[:, 1].mean() - x[:, 2].mean()), below=int(x[:, 1].sum()), above=int(x[:, 2].sum()), width=float(10 ** np.median(x[:, 3])), p=p,
                         now=[10 ** now[0], 10 ** now[1]], now_width=10 ** (now[1] - now[0])))
    b0 = rows[0]
    for r in rows: r["passes"] = bool(r["score"] < b0["score"] and r["later"] < b0["later"] and .75 <= r["held"] <= .85 and r["p"] < .05)
    cut = str(D.days[D.last - 700]); D2 = C.ZD(cut=cut); t = D2.last - (D2.last - D2.idx(dt.date(2013, 1, 6))) % 7                # no look-ahead: same range from data cut at that date
    for v in V:
        a, b, k = rng(D2, h, long_parts(D2, h), t, v, .8), rng(D, h, P, t, v, .8), rng(D, h, P, t, v, .8, leak=True); assert np.allclose(a, b, atol=1e-9), (v, a, b)
    assert not np.allclose(k, b), "the look-ahead check can't fail"
    return dict(length=h, n=n, first=str(D.days[np.array(o)[m][0]]), separate=n * 7 / h, rows=rows)


def middle_half(h):
    """the page's own recipe with quartiles; [low, high, held, below, above, n] for the middle half, and the 80% range by the same code as a check"""
    D = C.ZD(); y = np.asarray(D.y, float); o = R.origins_for(D, "W16", h); out = {}
    for share in (.5, .8):
        a = (1 - share) / 2
        if h in N.ADOPT:
            parts = N.setup(D, h, "term"); s = parts[1]
            def f(t): p = N.pool_at(D, t, h, parts[2], N.CYCLE); return (y[t] + s[t] * C.q_floor(p, a), y[t] + s[t] * C.q_floor(p, 1 - a))
        elif h in C.NEAR:
            M = C.shipped_model(h); us, zs = C.z_pool_arrays(D, M, h); sg = C.sigma(D)
            def f(t): p = np.sort(zs[us <= t - h]); c = sg[t] * math.sqrt(h); q = M.point(D, t, h); return (q + c * C.q_floor(p, a), q + c * C.q_floor(p, 1 - a))
        else:
            P = long_parts(D, h)
            def f(t): return rng(D, h, P, t, ("2016", "plain", "tails"), share)
        r = [(f(t), y[t + h]) for t in o]; r = [(b, v) for b, v in r if b]; n = len(r); lo, hi = sum(v < b[0] for b, v in r), sum(v > b[1] for b, v in r); now = f(D.last)
        out["%d%%" % (100 * share)] = dict(n=n, held=1 - (lo + hi) / n, below=lo, above=hi, now=[10 ** now[0], 10 ** now[1]], width=10 ** (now[1] - now[0]), past_width=float(10 ** np.median([b[1] - b[0] for b, _ in r])))
    return dict(length=h, **out)


if __name__ == "__main__":
    with mp.get_context("fork").Pool(8) as p: a = p.map_async(run_long, (180, 365), chunksize=1); b = p.map_async(middle_half, (1, 7, 30, 90, 180, 365), chunksize=1); A, B = a.get(), b.get()
    for x in A:
        print(f"\n{x['length']} days, {x['n']} tests from {x['first']}, {x['separate']:.1f} separate stretches")
        for r in x["rows"]: print(f"  {r['version']:16s} score {r['score']:.4f} later {r['later']:.4f} held {r['held']:.1%} below {r['below']} above {r['above']} width x{r['width']:.2f} p {r['p']:.4f} now ${r['now'][0]:,.0f} to ${r['now'][1]:,.0f} (x{r['now_width']:.2f}) {'PASSES' if r['passes'] else ''}")
    print()
    for x in B:
        for k in ("50%", "80%"): r = x[k]; print(f"{x['length']:>4} d {k}: held {r['held']:.1%} of {r['n']} (below {r['below']}, above {r['above']}) now ${r['now'][0]:,.0f} to ${r['now'][1]:,.0f} (x{r['width']:.2f}; usual x{r['past_width']:.2f})")
    json.dump(dict(data_end=str(C.ZD().days[-1]), eighty=A, half=B), open(os.path.join(HERE, "range_test.json"), "w"), indent=1, default=lambda v: v.item())
