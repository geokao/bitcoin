"""sweep_weekday_check.py: does the 1-year sweep depend on the weekday the tests start on?
POST HOC: written on 2026-12-23 after the results were seen, because the thinnest margin in the sweep (MACD, +0.00008) is close to a dead heat. It is outside
the plan (zoo/PREREG-2026-12-23-PASS3.md), decides nothing and changes no method or count. build_params.py (rule 19) reads its output for one paragraph of the fine print.
Same forecasts, score (median |log10 error|) and dates as the zoo's 1-year table, but a test starts on every day from 2016-07-10, not only on Sundays. It covers every
outside model whose 1-year forecast needs no refit per date (rules B-signal, B-anchor, A-fixed; A-fixed only from its first official date, as in the zoo). The rest refit a curve at each
date, which would take over an hour; the smallest official margin among them is in the output (`refit_smallest_margin`).
Difference = the rival's median miss minus the page's method's on the dates both have; above zero = the page's method did better. 90% interval: moving blocks of 371 days
(53 weeks, as in the weekly tests), 2,000 draws, one fixed seed.
Usage: python3 sweep_weekday_check.py      writes sweep_weekday_check.json (a few seconds; run after zoo/run.py)"""
import sys, os, json, math, datetime as dt
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dvol_blend_test as B   # noqa: E402  (puts zoo/ on the path)
import numpy as np            # noqa: E402
C, H, DAY = B.C, 365, ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def main():
    Z = json.load(open(os.path.join(C.ZOO, "results.json"))); D = C.ZD(); rows = {r["id"]: r for r in Z["lengths"][str(H)]["rows"] if r.get("bin")}
    t0 = D.idx(dt.date(2016, 7, 10)); o = np.arange(t0, D.last - H + 1); y = D.y[o + H]; wd = np.array([D.days[t].weekday() for t in o]); ours = np.abs(C.shipped_daily(D, H)[o] - y); assert np.isfinite(ours).all()
    med = lambda v: float(np.median(v)); out, skipped = {}, []
    s = np.random.default_rng(C.SEED).integers(0, len(o) - 371 + 1, (2000, math.ceil(len(o) / 371))); ix = (s[:, :, None] + np.arange(371)).reshape(2000, -1)[:, :len(o)]
    for r in sorted(rows.values(), key=lambda r: r["diff"]):
        if r["id"] in ("R1", "R2", "B_LINE"): continue
        if r["rule"] not in ("B-signal", "B-anchor", "A-fixed"): skipped.append(r["id"]); continue
        M = C.from_module(C.load_model(r["id"])); f = [M.point(D, int(t), H) for t in o]; e = np.array([np.nan if v is None else v for v in f]) - y; e[o < (D.idx(dt.date.fromisoformat(r["start"])) if r["rule"] == "A-fixed" else 0)] = np.nan; ok = np.isfinite(e); a = np.abs(e)
        d = {DAY[w]: dict(n=int((ok & (wd == w)).sum()), diff=med(a[ok & (wd == w)]) - med(ours[ok & (wd == w)]), ours=med(ours[ok & (wd == w)])) for w in (6, 0, 1, 2, 3, 4, 5)}
        assert d["Sunday"]["n"] == r["n"] and abs(d["Sunday"]["diff"] - r["diff"]) < 1e-12, (r["id"], "the Sunday starts are not the official test", d["Sunday"], r["n"], r["diff"])
        ci = None
        if ok.all(): ci = [float(v) for v in np.percentile(np.median(a[ix], 1) - np.median(ours[ix], 1), [5, 95])]
        A = dict(n=int(ok.sum()), score=med(a[ok]), ours=med(ours[ok]), diff=med(a[ok]) - med(ours[ok]), ci90=ci)
        out[r["id"]] = dict(all_days=A, by_weekday=d, weekdays_ours_better=sum(v["diff"] > 0 for v in d.values()), official=dict(n=r["n"], diff=r["diff"], ci90=r["ci90"]))
        print(f"{r['id']:<16} every day {A['diff']:+.5f} ({A['diff'] / A['ours']:+.1%})" + (f" [{ci[0]:+.4f}, {ci[1]:+.4f}]" if ci else "") + f" n {A['n']} · ours better on {out[r['id']]['weekdays_ours_better']} of 7 · " + " ".join(f"{k[:3]} {v['diff']:+.5f}" for k, v in d.items()), flush=True)
    json.dump(dict(post_hoc=True, data_end=str(D.days[D.last]), made_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), h=H, first=str(D.days[o[0]]), last=str(D.days[o[-1]]), run=len(out), ahead_every_day=sum(v["all_days"]["diff"] > 0 for v in out.values()),
                   better_than_ours_on_a_weekday={k: {w: x["diff"] for w, x in v["by_weekday"].items() if x["diff"] < 0} for k, v in out.items() if v["weekdays_ours_better"] < 7},
                   not_run_refit_models=skipped, refit_smallest_margin=min((rows[i]["diff"], rows[i]["diff"] / rows[i]["shipped_score"], i) for i in skipped), models=out), open(os.path.join(HERE, "sweep_weekday_check.json"), "w"), indent=1); J = json.load(open(os.path.join(HERE, "sweep_weekday_check.json"))); print(J["run"], "run,", J["ahead_every_day"], "behind ours with a test every day; ahead of ours on some weekday:", J["better_than_ours_on_a_weekday"]); print("not run (a refit at every date):", len(skipped), skipped, J["refit_smallest_margin"])


if __name__ == "__main__": main()
