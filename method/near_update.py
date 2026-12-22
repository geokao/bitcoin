"""near_update.py: the 1-month and 3-month method adopted on 2026-12-21, AFTER the first results and the rival tests (post hoc,
labelled so everywhere). Everything here is scored on the same history as those tests. It changes no frozen rule or result.

Why: two independent reviews found that the first method's ranges at 1 and 3 months leaned high, because they used swings
since 2011, and that they treated today's jumpiness as if it would last the whole period. One reviewer wrote the rule below out
in full before seeing any result for it. It was then run once as written; every other variant tried is listed in TRIED.

RW_TERM (point = today's price), h in days, y = log10 close, r_d = y_d - y_{d-1}:
  v_fast(t) = the EWMA variance of PREREG-nearterm (lambda 0.94, same seed)
  v_slow(t) = mean of r_d^2 over the 365 days t-364 .. t
  k_h       = (1 - 0.94^h) / (h (1 - 0.94))
  v_h(t)    = v_slow(t) + k_h (v_fast(t) - v_slow(t));   s_h(t) = sqrt(h v_h(t))
  z_u       = (y_{u+h} - y_u) / s_h(u), every daily u with max(2011-01-01, t - 1461) <= u <= t - h
  range     = y_t + s_h(t) [q10(z), q90(z)], percentile index int(p (N - 1)); under 365 z -> no range

Adopted where it meets the thresholds of the 2026-12-20 rule (a lower mean 80% interval score on the weekly tests from
2016-07-10 with the 90% interval of the difference below 0, and 75% to 85% held). Those thresholds were written for other
candidates. Writes near_update.json beside this file. zoo/ = beside this file (public repo: method/zoo) or one level up.
Run after `python3 zoo/run.py`. Usage: python3 near_update.py
"""
import sys, os, json, math, datetime as dt
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ZOO = next(p for p in (os.path.join(HERE, "zoo"), os.path.join(HERE, "..", "zoo")) if os.path.exists(os.path.join(p, "results.json")))
sys.path.insert(0, ZOO)
import common as C        # noqa: E402
import numpy as np        # noqa: E402
import run as R           # noqa: E402

ID, NEAR, ADOPT = "RW_TERM", (1, 7, 30, 90), (30, 90)
CYCLE, SLOW, NEED, PHI = 1461, 365, 365, C.LAM
CUTS = [dt.date(2018, 12, 16), dt.date(2020, 5, 10), dt.date(2022, 6, 19), dt.date(2024, 9, 29)]
STARTS = [dt.date(2012, 1, 1), dt.date(2012, 7, 1), dt.date(2012, 11, 28), dt.date(2013, 1, 1), dt.date(2013, 7, 1),
          dt.date(2014, 1, 1), dt.date(2014, 7, 1), dt.date(2015, 1, 1), dt.date(2016, 7, 10)]
# every other version tried on this history at 1 and 3 months: (name, volatility, pool). pool: a start date, or a length in days
TRIED = ([(f"swings since {s}", "fast", s) for s in STARTS] + [(f"swings of the last {n} years", "fast", round(n * 365.25)) for n in (4, 6, 8)]
         + [("fading volatility, swings since 2011", "term", C.POOL0), ("start picked as it went", "fast", "walk")])


def scale(D, h, kind):
    """s_h(t) for every day t (nan before it is defined)"""
    fast = C.sigma(D) ** 2
    if kind == "fast": return np.sqrt(fast * h)
    y = np.asarray(D.y, float); r2 = np.r_[0.0, np.diff(y) ** 2]; cs = np.cumsum(r2)
    slow = np.full(len(y), np.nan); slow[SLOW:] = (cs[SLOW:] - cs[:-SLOW]) / SLOW
    return np.sqrt(h * (slow + (1 - PHI ** h) / (h * (1 - PHI)) * (fast - slow)))


def setup(D, h, kind):
    y = np.asarray(D.y, float); s = scale(D, h, kind); z = np.full(len(y), np.nan); u = np.arange(D.idx(C.POOL0), D.last - h + 1)
    z[u] = (y[u + h] - y[u]) / s[u]
    return y, s, z


def pool_at(D, t, h, z, pool, leak=False):
    u0 = D.idx(C.POOL0); a = D.idx(pool) if isinstance(pool, dt.date) else max(u0, t - pool)
    p = z[a:(min(t, D.last - h) if leak else t - h) + 1]; return np.sort(p[np.isfinite(p)])


def band(D, t, h, parts, pool, leak=False):
    y, s, z = parts; p = pool_at(D, t, h, z, pool, leak)
    if len(p) < NEED or not np.isfinite(s[t]): return None
    return y[t] + s[t] * C.q_floor(p, .1), y[t] + s[t] * C.q_floor(p, .9)


def score(D, o, h, parts, pool):
    """per test date: loss, below, above (nan where there is no range)"""
    L, B, A = (np.full(len(o), np.nan) for _ in range(3))
    for i, t in enumerate(o):
        b = band(D, t, h, parts, pool(t) if callable(pool) else pool)
        if b: v = float(parts[0][t + h]); L[i] = C.winkler(b[0], b[1], v); B[i] = v < b[0]; A[i] = v > b[1]
    return L, B, A


def walker(D, h, parts):
    """the pool start with the best score so far: weekly tests from 2013-01-06, outcomes finished by t, each start on dates it shares with 2011"""
    menu = [dt.date(a, 1, 1) for a in range(2011, 2017)]; g = np.arange(D.idx(dt.date(2013, 1, 6)), D.last - h + 1, 7)
    hist = [score(D, g, h, parts, s)[0] for s in menu]
    def f(t):
        done = g + h <= t; gain = []
        for s, a in zip(menu, hist):
            d = (a - hist[0])[done]; d = d[np.isfinite(d)]; gain.append(d.mean() if len(d) >= 52 else np.inf)
        return menu[int(np.argmin(gain))] if np.isfinite(gain[0]) else menu[0]
    return f


def main():
    res = json.load(open(os.path.join(ZOO, "results.json"))); D = C.ZD(); y = np.asarray(D.y, float); out = {}
    assert res["meta"]["coinmetrics_file_sha"] == C.sha_file(C.CM_FILE), "zoo/results.json was made on another data file"
    hs, ds = C.harness_sha(), res["entries"]; shas = {e["id"]: e["model_sha"] for e in ds}; data = res["meta"].get("data_sha") or C.data_sha()
    cut = [(c, C.ZD(cut=str(c))) for c in CUTS]
    for h in NEAR:
        o = R.origins_for(D, "W16", h); IX = R.draws(D, "W16", h); Ls, _, Ks = R.losses(D, R.shipped_as_model(h), h, o); q = np.array(o)
        parts = setup(D, h, "term"); L, B, A = score(D, o, h, parts, CYCLE); m = np.isfinite(L) & np.isfinite(Ls); K = 1 - B - A
        # controls: cut data must give the same range; a pool that peeks must not; a copy of the first method must show no lead
        same = max(abs(a - b) for c, X in cut for a, b in zip(band(D, D.idx(c), h, parts, CYCLE), band(X, X.last, h, setup(X, h, "term"), CYCLE)))
        peek = max(abs(a - b) for c, X in cut for a, b in zip(band(D, D.idx(c), h, parts, CYCLE, leak=True), band(X, X.last, h, setup(X, h, "term"), CYCLE)))
        old, _, _ = score(D, o, h, setup(D, h, "fast"), C.POOL0)
        assert same < 1e-12 and peek > 1e-6, (h, same, peek)
        if h != 7: assert abs(np.nanmean(old) - np.nanmean(Ls)) < 1e-12, "the first method is not reproduced"
        def lead(a, ok): bd = C.boot_diffs(a, Ls, ok, IX, h); d = float(C.agg(a[ok], h) - C.agg(Ls[ok], h)); return d, [float(np.nanpercentile(bd, 5)), float(np.nanpercentile(bd, 95))], np.where(np.isfinite(bd), bd, d)
        d, ci, bd = lead(L, m); fam = {ID: (d, bd)}; tried = []
        for nm, vol, pool in TRIED:
            pt = setup(D, h, vol); a, b_, a_ = score(D, o, h, pt, walker(D, h, pt) if pool == "walk" else pool); ok = np.isfinite(a) & np.isfinite(Ls); x = lead(a, ok); fam[nm] = (x[0], x[2])
            tried.append(dict(name=nm, n=int(ok.sum()), diff=x[0], ci90=x[1], held=float(1 - b_[ok].mean() - a_[ok].mean())))
        # the rivals of the zoo, now against the new method (their own losses, from the zoo's cache when it is there)
        rows = {r["id"]: r for r in res["lengths"][str(h)]["rows"]}; rivals = []
        for i, r in rows.items():
            if not r.get("bin"): continue
            M = C.from_module(C.load_model(i)); (a, e, k), _ = R.cached_losses(D, M, h, o, lambda i=i: R.fc_cache_path(i, shas[i], hs, data))
            em = R.entry_mask(D, M.meta, o, h); x, _ = R.row_for(D, M, h, "W16", o, Ls, extra_mask=em, cached=(a, e, k))
            assert abs(x["diff"] - r["diff"]) < 1e-9, f"{i} at {h}: not the published row"
            if r["counted"]: fam[i] = lead(a, np.isfinite(a) & np.isfinite(Ls) & em)[::2]
            n, _ = R.row_for(D, M, h, "W16", o, L, extra_mask=em, cached=(a, e, k))
            rivals.append(dict(id=i, kin=r["kin"], counted=r["counted"], bin=n["bin"], diff=n["diff"], ci90=n["ci90"], n=n["n"], start=n["start"], was=r["bin"]))
        top = np.full(len(IX), -np.inf)
        for v, b in fam.values():
            sd = float(np.std(b)); top = np.maximum(top, (v - b) / sd) if sd > 0 else top
        t = -d / float(np.std(bd)); p = float(np.mean(top >= t))
        win = {}
        for w in ("W19", "W22"):
            ok = m & (q >= D.idx(C.WSTART[w])); win[w] = dict(n=int(ok.sum()), diff=float((L - Ls)[ok].mean()), held=float(K[ok].mean()))
        wk = []
        for g in range(7):
            oo = [x + g for x in o if x + g + h <= D.last]; a, b_, a_ = score(D, oo, h, parts, CYCLE); f, _, _ = R.losses(D, R.shipped_as_model(h), h, oo); ok = np.isfinite(a) & np.isfinite(f)
            wk.append(dict(diff=float((a - f)[ok].mean()), held=float(1 - b_[ok].mean() - a_[ok].mean())))
        yr = np.array([D.days[x].year for x in o]); pz = pool_at(D, D.last, h, parts[2], CYCLE); rg = band(D, D.last, h, parts, CYCLE); f0 = R.forecast(D, R.shipped_as_model(h), D.last, h)
        ok_rule = ci[1] < 0 and .75 <= K[m].mean() <= .85; assert (h not in ADOPT) or ok_rule, h
        out[str(h)] = dict(adopted=h in ADOPT, meets_thresholds=bool(ok_rule), n=int(m.sum()), score=float(L[m].mean()), first_method=C.SHIPPED[h], first_score=float(Ls[m].mean()),
                           diff=d, share=d / float(Ls[m].mean()), ci90=ci, held=float(K[m].mean()), below=float(B[m].mean()), above=float(A[m].mean()),
                           first_held=float(Ks[m].mean()), first_below=None if h == 7 else float(score(D, o, h, setup(D, h, "fast"), C.POOL0)[1][m].mean()),
                           t=t, p_family=p, family=len(fam), windows=win, weekdays=wk, by_year={str(v): float((L - Ls)[m & (yr == v)].mean()) for v in sorted(set(yr[m]))},
                           tried=tried, rivals=rivals, counts=C.kin_counts(rivals), bins_all={b: sum(r["bin"] == b for r in rivals) for b in ("clearly worse", "tied", "lower")},
                           q=[C.q_floor(pz, .1), C.q_floor(pz, .5), C.q_floor(pz, .9)], q_n=len(pz), k=(1 - PHI ** h) / (h * (1 - PHI)), s_now=float(parts[1][D.last]),
                           range_now=[10 ** rg[0], 10 ** rg[1]], first_range_now=[10 ** f0[0], 10 ** f0[1]], controls=dict(cut_max_diff=same, peek_diff=peek))
        print(f"{h:>2} d {'ADOPTED' if h in ADOPT else 'not adopted'}: {d:+.4f} ({d / Ls[m].mean():+.1%}) [{ci[0]:+.4f}, {ci[1]:+.4f}] held {K[m].mean():.1%} (below {B[m].mean():.1%}, above {A[m].mean():.1%}; first method {Ks[m].mean():.1%}) t {t:.2f} p {p:.4f} over {len(fam)} tried")
        print(f"     rivals now: {out[str(h)]['bins_all']} · counted {({b: v['models'] for b, v in out[str(h)]['counts'].items()})}")
        print(f"     lower, not counted: {[r['id'] for r in rivals if r['bin'] == 'lower' and not r['counted']]} · range {rg and [round(10 ** x) for x in rg]} (first method {[round(10 ** x) for x in f0[:2]]}) · cut {same:.1e} peek {peek:.3f}")
    doc = dict(id=ID, date="2026-12-21", post_hoc=True, data_end=str(D.days[D.last]), coinmetrics_file_sha=res["meta"]["coinmetrics_file_sha"], results_sha=C.sha_file(os.path.join(ZOO, "results.json")),
               cycle_days=CYCLE, slow_days=SLOW, phi=PHI, lengths=out)
    json.dump(doc, open(os.path.join(HERE, "near_update.json"), "w"), indent=1)


if __name__ == "__main__": main()
