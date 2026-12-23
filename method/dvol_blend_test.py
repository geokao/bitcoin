"""dvol_blend_test.py: would the page's own ranges score better with half of their variance taken from DVOL? One fixed blend, no tuning.
Every rule below was written down before any score, in zoo/PREREG-2026-12-23-PASS3.md, section 5.

h in days, y = log10 close, DVOL = Deribit's 30-day implied volatility index, daily close, % a year (daily from 2021-03-24):
  v_live(t)  = the page's own daily variance at that length: the EWMA (lambda 0.94) at 1 and 7 days, RW_TERM's v_h(t) at 30 and 90 days
  v_dvol(t)  = (DVOL_t / 100)^2 / (365 ln(10)^2)
  v(t)       = 0.5 v_live(t) + 0.5 v_dvol(t) on a day with a DVOL value, v_live(t) on any other day
  s_h(t)     = sqrt(h v(t));   z_u = (y_{u+h} - point_u) / s_h(u) over the past days the page's method uses, u + h <= t
  range      = point_t + s_h(t) [q10(z), q90(z)];   point, days used, minimum count and percentile rule = the page's method, unchanged
Compared on the same weekly tests with the page's method (RW_VOL at 1 day, PULL_VOL at 7, RW_TERM at 30 and 90) and with DVOL's own range.
The bar, on the dates with a DVOL value: rules 3 to 6 of CHALLENGE-RULES.md with DVOL's own range in the luck test as an earlier version, and a
lower score than DVOL's own range. Known limit: most past errors were divided by the page's own scale, and at 1 and 7 days the blend's scale on
DVOL days is a median 8.8% above it, so those ranges come out wider than a matched set of past errors would make them.

Usage:  python3 dvol_blend_test.py --controls     the controls only, no score is printed
        python3 dvol_blend_test.py                everything; writes dvol_blend_test.json. Run after zoo/run.py and near_update.py
"""
import sys, os, json, math, datetime as dt
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import near_update as N   # noqa: E402  (puts zoo/ on the path)
import common as C        # noqa: E402
import numpy as np        # noqa: E402
import run as R           # noqa: E402
import challenge_gate as G  # noqa: E402

WEIGHT, METHOD = 0.5, {1: "RW_VOL", 7: "PULL_VOL", 30: "RW_TERM", 90: "RW_TERM"}
WINDOWS = {"dvol": "every weekly test from 2016-07-10 whose start date has a DVOL value", "W22": "weekly tests from 2022-01-02, the dates the rival tests use for DVOL",
           "full": "every weekly test from 2016-07-10; before 2021-03-24 the blend is the page's method"}


def dvol_var(D):
    """daily variance of the log10 return that DVOL implies; nan on a day without a value of its own"""
    v = np.full(len(D.days), np.nan)
    for d, x in json.load(open(C.EXTRA_FILE))["series"]["DVOL"]["data"]:
        q = dt.date.fromisoformat(d)
        if D.days[0] <= q <= D.days[D.last] and x: v[D.idx(q)] = (x / 100.0) ** 2 / 365.0 * C.ZLN10 ** 2
    return v


def live_var(D, h): return C.sigma(D) ** 2 if h in (1, 7) else N.scale(D, h, "term") ** 2 / h


def blend_var(D, h, w=WEIGHT):
    v = live_var(D, h).copy(); d = dvol_var(D); has = np.isfinite(d); v[has] = (1 - w) * v[has] + w * d[has]; return v


def setup(D, h, v):
    y = np.asarray(D.y, float); p = C.shipped_daily(D, 7) if h == 7 else y; s = np.sqrt(h * v); z = np.full(len(y), np.nan)
    u = np.arange(D.idx(C.POOL0), D.last - h + 1); z[u] = (y[u + h] - p[u]) / s[u]
    return p, s, z


def band(D, t, h, parts, leak=False):
    """(low, high, point) or None: the page's own range recipe on the given variance"""
    p, s, z = parts; short = h in (1, 7); u0 = D.idx(C.POOL0)
    q = z[(u0 if short else max(u0, t - N.CYCLE)):(min(t, D.last - h) if leak else t - h) + 1]; q = np.sort(q[np.isfinite(q)])
    if len(q) < (C.MIN_Z if short else N.NEED) or not (np.isfinite(s[t]) and np.isfinite(p[t])): return None
    return p[t] + s[t] * C.q_floor(q, .1), p[t] + s[t] * C.q_floor(q, .9), p[t]


def score(D, o, h, f):
    """per test: loss, held, width; f(t) -> (low, high, point) or None"""
    out = np.full((3, len(o)), np.nan)
    for i, t in enumerate(o):
        b = f(t)
        if b: y = float(D.y[t + h]); out[:, i] = C.winkler(b[0], b[1], y), b[0] <= y <= b[1], b[1] - b[0]
    return out


def controls(D, dvol):
    """nothing here prints or returns a score"""
    has = np.isfinite(dvol_var(D)); first = D.idx(dt.date(2021, 3, 24)); assert has[first:].all() and not has[:first].any(), "DVOL's days changed"
    stored = json.load(open(os.path.join(N.ZOO, "results.json"))); near = json.load(open(os.path.join(HERE, "near_update.json"))); rows = []
    for h in C.NEAR:
        o = R.origins_for(D, "W16", h); live = G.page_losses(D, h, o); zero = setup(D, h, blend_var(D, h, 0.0)); mix = setup(D, h, blend_var(D, h))
        copy = score(D, o, h, lambda t: band(D, t, h, zero))[0]; assert (np.isfinite(copy) == np.isfinite(live)).all(); same = float(np.nanmax(np.abs(copy - live)))
        before = float(np.nanmax([abs(a - b) for t in o if t < first for a, b in zip(band(D, t, h, zero), band(D, t, h, mix))])); assert sum(t < first for t in o) > 200
        cut = peek = 0.0; moved = 0.0
        for c in C.LA_DATES + ["2021-06-20", "2023-10-01", "2025-08-10"]:
            X = C.ZD(cut=c); t = X.last; a, b, k = band(D, t, h, mix), band(X, t, h, setup(X, h, blend_var(X, h))), band(D, t, h, mix, leak=True)
            if a is None: assert b is None; continue
            cut = max(cut, max(abs(x - y) for x, y in zip(a, b))); peek = max(peek, max(abs(x - y) for x, y in zip(k, b))); moved = max(moved, abs(a[1] - band(D, t, h, zero)[1]))
        m = R.entry_mask(D, dvol.meta, o, h); Ld = R.losses(D, dvol, h, o)[0]; r = compare(D, h, o, Ld, live, m)
        src = next(x for x in (stored["lengths"][str(h)]["rows"] if h in (1, 7) else near["lengths"][str(h)]["rivals"]) if x["id"] == "DVOL")
        gap = max(abs(r["diff"] - src["diff"]), abs(r["ci90"][0] - src["ci90"][0]), abs(r["ci90"][1] - src["ci90"][1])); assert r["n"] == src["n"], (h, r["n"], src["n"])
        assert same < 1e-12 and before == 0.0 and cut < 1e-12 and peek > 1e-6 and moved > 1e-6 and gap < 1e-9, (h, same, before, cut, peek, moved, gap)
        rows.append(dict(h=h, weight_0_equals_page_method=same, equal_before_dvol=before, cut_data_max_diff=cut, peeking_pool_diff=peek, blend_moves_range_by=moved, stored_dvol_row_max_diff=gap))
        print(f"VERIFIED: {h} d controls -> weight 0 = the page's method (max |diff| {same:.1e}) · equal before DVOL starts ({before:.1e}) · cut data ({cut:.1e}), a pool that peeks is caught ({peek:.1e}) · "
              f"DVOL against the page's method = the stored row (max |diff| {gap:.1e}, n {r['n']})", flush=True)
    return rows


def compare(D, h, o, La, Lb, mask):
    m = mask & np.isfinite(La) & np.isfinite(Lb); bd = C.boot_diffs(La, Lb, m, R.draws(D, "W16", h), h); n = int(m.sum()); d = float(La[m].mean() - Lb[m].mean())
    return dict(n=n, stretches=round(n / C.block(h), 1), first=str(D.days[o[int(np.argmax(m))]]), score=float(La[m].mean()), against=float(Lb[m].mean()), diff=d, share=d / float(Lb[m].mean()),
                ci90=[float(np.nanpercentile(bd, 5)), float(np.nanpercentile(bd, 95))])


def main():
    D = C.ZD(); dvol = C.from_module(C.load_model("DVOL")); ctl = controls(D, dvol)
    if "--controls" in sys.argv: return
    res = json.load(open(os.path.join(N.ZOO, "results.json"))); has = np.isfinite(dvol_var(D)); out = {}
    for h in C.NEAR:
        o = R.origins_for(D, "W16", h); q = np.array(o); live, mix = setup(D, h, live_var(D, h)), setup(D, h, blend_var(D, h))
        S = dict(blend=score(D, o, h, lambda t: band(D, t, h, mix)), page=score(D, o, h, lambda t: band(D, t, h, live)), dvol=score(D, o, h, lambda t: dvol._band(D, t, h)))
        wins = {}
        for w, mask in (("dvol", has[q]), ("W22", q >= D.idx(C.WSTART["W22"])), ("full", np.ones(len(o), bool))):
            pairs = [("blend", "page")] + ([("blend", "dvol"), ("dvol", "page")] if w != "full" else [])
            wins[w] = {f"{a} vs {b}": compare(D, h, o, S[a][0], S[b][0], mask) for a, b in pairs}
            wins[w]["held"] = {k: float(v[1][mask & np.isfinite(v[1])].mean()) for k, v in S.items() if w != "full" or k != "dvol"}
            wins[w]["middle_width"] = {k: float(10 ** np.median(v[2][mask & np.isfinite(v[2])])) for k, v in S.items() if w != "full" or k != "dvol"}
        yr = np.array([D.days[t].year for t in o]); yrs = {str(a): dict(n=int(k.sum()), blend_vs_page=float((S["blend"][0] - S["page"][0])[k].mean()), blend_vs_dvol=float((S["blend"][0] - S["dvol"][0])[k].mean()))
                                                           for a in range(2021, 2027) for k in [has[q] & (yr == a)]}
        # the bar for a new method (CHALLENGE-RULES.md, rules 3 to 6), on the dates that have a DVOL value; DVOL's own range was scored before, so rule 4 puts it in the pool
        M = C.Model("DVOL_BLEND", dict(id="DVOL_BLEND", rule="combination", family="A", kin="VOL"), lambda DD, t, hh: float(mix[0][t]) if hh == h else None, band_kind="own",
                    band_fn=lambda DD, t, hh, leak=False: band(DD, t, hh, mix) if has[t] else None)
        gate = G.judge(D, M, h, res, tried=(dvol,)).strip(); ok = ": PASS" in gate; beats = wins["dvol"]["blend vs dvol"]["diff"] < 0; t = D.last
        now = {k: [round(10 ** v) for v in f(t)[:2]] for k, f in (("page", lambda t: band(D, t, h, live)), ("blend", lambda t: band(D, t, h, mix)), ("dvol", lambda t: dvol._band(D, t, h)))}      # printed, never saved
        out[str(h)] = dict(method=METHOD[h], windows=wins, by_year=yrs, challenge_rules_3_to_6=gate, passes_rules_3_to_6=ok, beats_dvol_alone=bool(beats), meets_the_bar=bool(ok and beats))
        for w in WINDOWS:
            for k, r in wins[w].items():
                if " vs " in k: print(f"{h:>2} d {w:<4} {k:<14} {r['score']:.5f} vs {r['against']:.5f}  {r['diff']:+.5f} ({r['share']:+.1%}) [{r['ci90'][0]:+.5f}, {r['ci90'][1]:+.5f}] n {r['n']} from {r['first']}")
            print(f"        held {({k: f'{v:.1%}' for k, v in wins[w]['held'].items()})} · middle width x {({k: f'{v:.3f}' for k, v in wins[w]['middle_width'].items()})}")
        print(f"        rules 3 to 6: {gate} · beats DVOL alone: {beats} · meets the bar: {ok and beats}\n        range on {D.days[t]} (not saved): {now}", flush=True)
    json.dump(dict(prereg="zoo/PREREG-2026-12-23-PASS3.md", made_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), weight=WEIGHT, data_end=str(D.days[D.last]), results_sha=C.sha_file(os.path.join(N.ZOO, "results.json")),
                   extra_file=os.path.basename(C.EXTRA_FILE), windows=WINDOWS, controls=ctl, lengths=out), open(os.path.join(HERE, "dvol_blend_test.json"), "w"), indent=1)


if __name__ == "__main__": main()
