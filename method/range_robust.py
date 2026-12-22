"""Report only, run after range_test.py: is the last-four-years range at 6 months and 1 year a fluke of one start day, one window length or one
period? Decides nothing, except "final": the rule the page uses since December 21, 2026. An independent review asked for it after the twelve
versions were scored: upper end from the last four years of errors, lower end the lower of the two 10th percentiles (since 2016, last four years).
Usage: python3 range_robust.py (about a minute; writes range_robust.json)"""
import sys, os, json, datetime as dt, multiprocessing as mp
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import range_test as X   # noqa: E402
C, R, np, HERE = X.C, X.R, X.np, X.HERE


def one(a):
    h, shift = a; D = C.ZD(); y = np.asarray(D.y, float); g = np.arange(D.idx(dt.date(2013, 1, 6)) + shift, D.last + 1, 7)
    f = np.array([np.nan if (v := C.shipped_point(D, h, int(t))) is None else v for t in g]); e = np.full(len(g), np.nan); ok = g + h <= D.last; e[ok] = y[g[ok] + h] - f[ok]
    s16 = D.idx(dt.date(2016, 7, 10)); out = {}
    def run(name, win, share=.8, both=False):
        r = []
        for i in np.where((g >= s16) & ok)[0]:
            t = g[i]; m = np.isfinite(e) & (g + h <= t) & (g >= s16); q = m if win is None else np.isfinite(e) & (g + h <= t) & (g >= t - win)
            if m.sum() < 52 or q.sum() < 52: continue
            a, b = X.ends(e[q], share, "tails"); a = min(a, X.ends(e[m], share, "tails")[0]) if both else a; r.append((D.days[t].year, C.winkler(a, b, e[i]) if share == .8 else np.nan, e[i] < a, e[i] > b, b - a))
        r = np.array(r, float); yr = {int(k): [round(float(1 - r[r[:, 0] == k][:, 2:4].sum() / (r[:, 0] == k).sum()), 2), int((r[:, 0] == k).sum())] for k in np.unique(r[:, 0])}
        m = np.isfinite(e) & (g >= (s16 if win is None else D.last - win)); a, b = X.ends(e[m], share, "tails"); a = min(a, X.ends(e[np.isfinite(e) & (g >= s16)], share, "tails")[0]) if both else a; mid = C.shipped_point(D, h, D.last)
        out[name] = dict(n=len(r), score=float(r[:, 1].mean()), held=float(1 - r[:, 2:4].sum() / len(r)), below=int(r[:, 2].sum()), above=int(r[:, 3].sum()), later=float(r[len(r) // 2:, 1].mean()), width=float(10 ** np.median(r[:, 4])), narrowest=float(10 ** r[:, 4].min()), by_year=yr, now=[float(10 ** (mid + a)), float(10 ** (mid + b))])
    run("today", None)
    for w in ((2, 3, 4, 5, 6) if shift == 0 else (4,)): run(f"{w}y", int(round(365.25 * w)))
    run("final", 1461, both=True)
    if shift == 0: run("half today", None, .5); run("half 4y", 1461, .5)
    return dict(length=h, shift=shift, res=out)


if __name__ == "__main__":
    with mp.get_context("fork").Pool(8) as p: Z = p.map(one, [(h, k) for h in (180, 365) for k in range(7)], chunksize=1)
    for z in Z:
        for k, r in z["res"].items():
            if z["shift"] == 0: print(f"{z['length']} {k:10s} n {r['n']} score {r['score']:.4f} held {r['held']:.1%} ({r['below']} below, {r['above']} above) width x{r['width']:.2f} now ${r['now'][0]:,.0f} to ${r['now'][1]:,.0f} (x{r['now'][1] / r['now'][0]:.2f})", r["by_year"] if k in ("final",) else "")
    for h in (180, 365): print(h, "seven start days: final score minus today's", [round(z["res"]["final"]["score"] - z["res"]["today"]["score"], 3) for z in Z if z["length"] == h], "held", [round(z["res"]["final"]["held"], 3) for z in Z if z["length"] == h])
    for h in (180, 365): print(h, "seven start days: 4y score minus today's", [round(z["res"]["4y"]["score"] - z["res"]["today"]["score"], 3) for z in Z if z["length"] == h], "held", [round(z["res"]["4y"]["held"], 3) for z in Z if z["length"] == h])
    json.dump(Z, open(os.path.join(HERE, "range_robust.json"), "w"), indent=1)
