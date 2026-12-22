"""challenge_gate.py: does a challenger replace the page's method at a length? (CHALLENGE-RULES.md, rules 3 to 6.)

Usage:  python3 challenge_gate.py <ID>        one registered model of zoo/models against the page's current methods
        python3 challenge_gate.py <ID> +<ID2> +<ID3>    the same, with the other versions you tried added to the pool of the luck test
        python3 challenge_gate.py             the controls only: planted entries scored inside the real pool of rivals
        python3 challenge_gate.py --sim       how often lucky and truly better challengers pass when tests overlap (minutes; add 30, 90 or 365 for one length)

The luck test, on the dates the challenger can be scored: lead = the page's score - the challenger's; t = lead / sd of its
bootstrap leads; p = the share of draws in which the largest centred lead / sd over the pool reaches t. Pool = the challenger and
every rival counted at that length with data on those dates, except rivals too far behind to matter (t < -sqrt(2 ln ln n), Hansen
2005). Draws: zoo/common.py master_draws (2,000 moving-block draws, seed 20261220) made on those dates.
"""
import sys, os, json, math, datetime as dt
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import near_update as N   # noqa: E402  (puts zoo/ on the path)
import common as C        # noqa: E402
import numpy as np        # noqa: E402
import run as R           # noqa: E402

LENGTHS, P_MAX = (1, 7, 30, 90, 180, 365), 0.05 / 6


def leads(L, Ls, IX, h):
    if h in C.NEAR: return float((Ls - L).mean()), (Ls[IX] - L[IX]).mean(axis=1)
    return float(np.median(Ls) - np.median(L)), np.median(Ls[IX], axis=1) - np.median(L[IX], axis=1)


def luck(Lc, Ls, pool, h):
    """(t, p, rivals kept) for the challenger's losses Lc against the page's Ls; pool = {id: losses}; all on the same test dates"""
    m = np.isfinite(Lc) & np.isfinite(Ls); n = int(m.sum()); IX = C.master_draws(n, h); I, b = leads(Lc[m], Ls[m], IX, h); sd = float(np.std(b))
    if I <= 0: return 0.0, 1.0, []
    if sd < 1e-12: return math.inf, 0.0, []                 # the same lead in every draw
    top = (b - I) / sd; kept = []; floor = -math.sqrt(2 * math.log(math.log(n)))
    for i, L in pool.items():
        if not np.isfinite(L[m]).all(): continue
        J, c = leads(L[m], Ls[m], IX, h); s = float(np.std(c))
        if s < 1e-12 or J / s < floor: continue
        kept.append(i); top = np.maximum(top, (c - J) / s)
    return I / sd, float(np.mean(top >= I / sd)), kept


def page_losses(D, h, o):
    if h in N.ADOPT:
        L, B, A = N.score(D, o, h, N.setup(D, h, "term"), N.CYCLE); return L
    return R.losses(D, R.shipped_as_model(h), h, o)[0]


def rivals(D, h, o, res):
    hs = C.harness_sha(); sha = {e["id"]: e["model_sha"] for e in res["entries"]}; out = {}
    for r in res["lengths"][str(h)]["rows"]:
        if not r.get("counted"): continue
        M = C.from_module(C.load_model(r["id"])); (L, _, _), _ = R.cached_losses(D, M, h, o, lambda: R.fc_cache_path(r["id"], sha[r["id"]], hs, res["meta"]["data_sha"]))
        out[r["id"]] = np.where(R.entry_mask(D, M.meta, o, h), L, np.nan)
    return out


def judge(D, M, h, res, tried=()):
    o = R.origins_for(D, "W16", h); Ls = page_losses(D, h, o); Lc, _, K = R.losses(D, M, h, o); Lc = np.where(R.entry_mask(D, M.meta, o, h), Lc, np.nan)
    m = np.isfinite(Lc) & np.isfinite(Ls); n = int(m.sum()); st = n / C.block(h)
    if st < 8: return f"{h:>3} d: not decided ({st:.1f} separate stretches; 8 needed)"
    pool = {k: v for k, v in rivals(D, h, o, res).items() if k != M.id}; tl = {V.id: R.losses(D, V, h, o)[0] for V in tried}
    pool.update({"tried " + i: np.where(np.isfinite(L), L, Ls) for i, L in tl.items()})      # a gap never drops a version: the page's own score stands in
    t, p, kept = luck(Lc, Ls, pool, h); q = np.array(o); d = float(C.agg(Lc[m], h) - C.agg(Ls[m], h))
    late = q[m][n // 2] if q[m][0] > D.idx(C.WSTART["W19"]) else D.idx(C.WSTART["W19"]); s = m & (q >= late)
    checks = {"score": d < 0, "luck": p < P_MAX, "later dates": C.agg(Lc[s], h) < C.agg(Ls[s], h)}
    if h in C.NEAR:
        same, held = [], []
        for g in range(7):
            oo = [x + g for x in o if x + g + h <= D.last]; a, _, k = R.losses(D, M, h, oo); f = page_losses(D, h, oo); w = np.isfinite(a) & np.isfinite(f) & R.entry_mask(D, M.meta, oo, h)
            same.append(a[w].mean() < f[w].mean()); held.append(float(np.mean(k[w])))
        checks["weekdays"] = all(same); checks["range"] = .75 <= np.mean(held) <= .85
    return f"{h:>3} d: {'PASS' if all(checks.values()) else 'no'}  difference {d:+.4f} on {n} dates, t {t:.2f}, p {p:.4f}, pool {len(kept) + 1} · " + " · ".join(f"{k} {'ok' if v else 'FAIL'}" for k, v in checks.items())


def controls(D, res):
    rng = np.random.default_rng(7); rows = []
    for h in LENGTHS:
        o = R.origins_for(D, "W16", h); Ls = page_losses(D, h, o); pool = rivals(D, h, o, res); g = np.isfinite(Ls); n = len(o)
        w = np.convolve(rng.normal(size=n + 200), np.ones(max(1, h // 7 + 1)), "valid")[:n]; w = (w - w.mean()) / w.std()     # overlaps like the tests do
        plant = {"perfect": np.where(g, 0.0, np.nan), "30% better": Ls * .7, "15% better": Ls * .85, "15% better, uneven": Ls * np.clip(.85 + .3 * w, 0, None), "copy": Ls.copy()}
        ps = {k: luck(v, Ls, pool, h)[1] for k, v in plant.items()}; assert ps["perfect"] < P_MAX and ps["copy"] == 1.0, (h, ps); rows.append(ps)
        print(f"{h:>3} d  " + " · ".join(f"{k} p {v:.4f}" for k, v in ps.items()) + "  | real rivals that lead: " + (", ".join(f"{i} {luck(L, Ls, {k: v for k, v in pool.items() if k != i}, h)[1]:.4f}" for i, L in pool.items() if np.nanmean(Ls[np.isfinite(L)] - L[np.isfinite(L)]) > 0) or "none"))
    return rows


def sim(reps=300, only=None):
    """Errors that overlap like real h-day tests; the page's method, 6 equally good rivals and one challenger, errors 0.8 correlated"""
    rng = np.random.default_rng(11)
    for h, n in ((30, 541), (90, 533), (365, 493)):
        if only and h != only: continue
        k = h // 7 + 1; hit = {}
        for cut in (0, .15, .3, .5):
            c = 0
            for _ in range(reps):
                e = rng.normal(size=(n + k - 1, 9)); e = .8 ** .5 * e[:, 8:] + .2 ** .5 * e[:, :8]; cs = np.cumsum(np.vstack([np.zeros(8), e]), axis=0); X = np.abs(cs[k:] - cs[:-k]) / k ** .5
                assert abs(e.std(axis=0) - 1).max() < .35; _, p, _ = luck(X[:, 1] * (1 - cut), X[:, 0], {i: X[:, i] for i in range(2, 8)}, h); c += p < P_MAX
            hit[cut] = c / reps
        print(f"{h:>3} d, {n} weekly tests: a challenger that is no better passes {hit[0]:.1%} of the time; 15% better {hit[.15]:.0%}; 30% better {hit[.3]:.0%}; 50% better {hit[.5]:.0%}", flush=True)


if __name__ == "__main__":
    if "--sim" in sys.argv: sim(only=int(sys.argv[2]) if len(sys.argv) > 2 else None); sys.exit()
    D = C.ZD(); res = json.load(open(os.path.join(N.ZOO, "results.json"))); ids = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not ids: controls(D, res)
    tried = [C.from_module(C.load_model(a[1:])) for a in ids if a.startswith("+")]
    for i in ids:
        if i.startswith("+"): continue
        for h in LENGTHS: print(judge(D, C.from_module(C.load_model(i)), h, res, tried), flush=True)
