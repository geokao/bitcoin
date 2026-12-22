"""near_grid.py: does the 1- and 3-month method depend on its exact settings, and does it meet the rules set for challengers?

1. 125 settings of the same rule: smoothing 0.90 to 0.97, slow window 180 to 730 days, swings of the last 3 to 6 years or since 2011;
   plus the one-year average alone (no fast part) and the fast part alone, both with four years of swings.
2. The luck test with every version ever scored in the pool: these 127, the 14 in near_update.py's list and the counted rivals.
3. Rules 3 to 6 of CHALLENGE-RULES.md for the adopted settings. (Rule 7, registered first, is not met: see UPDATE-2026-12-21.md.)
Usage: python3 near_grid.py [30 or 90]    (needs zoo/, after zoo/run.py and near_update.py). Writes near_grid-<length>.json
"""
import sys, os, json, math, itertools
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import near_update as N     # noqa: E402  (puts zoo/ on the path)
import challenge_gate as G  # noqa: E402
import common as C          # noqa: E402
import numpy as np          # noqa: E402
import run as R             # noqa: E402

LAMS, SLOWS, POOLS = (.90, .92, .94, .96, .97), (180, 270, 365, 545, 730), (1096, 1461, 1826, 2191, C.POOL0)


def ewma(r2, lam, seed):
    v = np.full(len(r2), np.nan); v[30] = seed
    for i in range(31, len(r2)): v[i] = lam * v[i - 1] + (1 - lam) * r2[i]
    return v


def parts(D, h, lam, slow, kind="blend"):
    y = np.asarray(D.y, float); r2 = np.r_[0.0, np.diff(y) ** 2]; cs = np.cumsum(r2); f = ewma(r2, lam, C.sigma(D)[30] ** 2)
    w = np.full(len(y), np.nan); w[slow:] = (cs[slow:] - cs[:-slow]) / slow; k = {"blend": (1 - lam ** h) / (h * (1 - lam)), "slow": 0.0, "fast": 1.0}[kind]
    s = np.sqrt(h * (w + k * (f - w))); z = np.full(len(y), np.nan); u = np.arange(D.idx(C.POOL0), D.last - h + 1); z[u] = (y[u + h] - y[u]) / s[u]
    return y, s, z


def main(h):
    D = C.ZD(); o = R.origins_for(D, "W16", h); IX = C.master_draws(len(o), h); Ls = R.losses(D, R.shipped_as_model(h), h, o)[0]; U = json.load(open(os.path.join(HERE, "near_update.json")))["lengths"][str(h)]
    fam, rows = {}, []
    def add(nm, L, B=None, A=None, keep=True):
        assert np.isfinite(L).all() or not keep, nm; d, b = -float((L - Ls).mean()), (Ls[IX] - L[IX]).mean(axis=1); fam[nm] = (d, b)
        if B is not None: rows.append(dict(name=nm, diff=-d, ci90=[-float(np.percentile(b, 95)), -float(np.percentile(b, 5))], held=float(1 - B.mean() - A.mean())))
    for lam, slow in itertools.product(LAMS, SLOWS):
        pt = parts(D, h, lam, slow)
        for pool in POOLS: add(f"{lam:.2f} / {slow} d / {'2011' if pool == C.POOL0 else round(pool / 365.25)}", *N.score(D, o, h, pt, pool))
    grid = list(rows); me = next(r for r in grid if r["name"] == "0.94 / 365 d / 4"); assert abs(me["diff"] - U["diff"]) < 1e-9, (me["diff"], U["diff"])
    for nm, kind in (("one-year average alone", "slow"), ("fast part alone", "fast")): add(nm, *N.score(D, o, h, parts(D, h, .94, 365, kind), N.CYCLE))
    for nm, vol, pool in N.TRIED:
        pt = N.setup(D, h, vol); L, B, A = N.score(D, o, h, pt, N.walker(D, h, pt) if pool == "walk" else pool); m = np.isfinite(L); L = np.where(m, L, Ls); add("tried: " + nm, L)
    res = json.load(open(os.path.join(N.ZOO, "results.json")))
    for i, L in G.rivals(D, h, o, res).items(): add("rival: " + i, np.where(np.isfinite(L), L, Ls), keep=False)
    top = np.max([(b - d) / sd for d, b in fam.values() for sd in [float(np.std(b))] if sd > 0], axis=0); d, b = fam[me["name"]]; t = d / float(np.std(b)); p = float(np.mean(top >= t))
    v = np.array([r["diff"] for r in grid]); c = np.array([r["held"] for r in grid]); worst = grid[int(np.argmax(v))]; held7 = float(np.mean([w["held"] for w in U["weekdays"]]))
    rules = {"3 better score": me["diff"] < 0, "4 more than luck": p < 0.05 / 6, "5 also since 2019": U["windows"]["W19"]["diff"] < 0, "5 all seven weekdays": all(w["diff"] < 0 for w in U["weekdays"]), "6 honest range": .75 <= held7 <= .85}
    out = dict(length=h, settings=len(grid), better=int((v < 0).sum()), diff_range=[float(v.min()), float(v.max())], rank=int((v < me["diff"]).sum()) + 1, held_range=[float(c.min()), float(c.max())], outside_75_85=int(((c < .75) | (c > .85)).sum()),
               weakest=worst, alone={r["name"]: r for r in rows[len(grid):]}, pooled=len(fam), t=t, p_pooled=p, held_seven_weekdays=held7, rules=rules, grid=grid)
    json.dump(out, open(os.path.join(HERE, f"near_grid-{h}.json"), "w"), indent=1)
    print(f"{h} d: {out['better']} of {len(grid)} settings beat the first method, {v.min():+.4f} to {v.max():+.4f}; the adopted one ranks {out['rank']}; held {c.min():.1%} to {c.max():.1%}, {out['outside_75_85']} outside 75-85%")
    print(f"   weakest: {worst['name']} {worst['diff']:+.4f} held {worst['held']:.1%}"); [print(f"   {r['name']}: {r['diff']:+.4f} [{r['ci90'][0]:+.4f}, {r['ci90'][1]:+.4f}] held {r['held']:.1%}") for r in rows[len(grid):]]
    for y, x in ((3, 1096), (4, 1461), (5, 1826), (6, 2191), ("2011", 0)):
        g = [r for r in grid if r["name"].endswith(f"/ {y}")]; print(f"   swings {y}: mean {np.mean([r['diff'] for r in g]):+.4f}, held {min(r['held'] for r in g):.1%} to {max(r['held'] for r in g):.1%}")
    print(f"   luck test, {len(fam)} versions and rivals pooled: t {t:.2f}, p {p:.4f} · held over seven weekday starts {held7:.1%} · rules {rules}")


if __name__ == "__main__":
    for h in ([int(sys.argv[1])] if len(sys.argv) > 1 else [30, 90]): main(h)
