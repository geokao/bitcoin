"""dvol_weekday_check.py: do DVOL's and the 50/50 blend's results depend on the weekday the tests start on?
POST HOC: written on 2026-12-23 after the results of dvol_blend_test.py were seen, because every weekly test here starts on a Sunday and DVOL's
interval at 1 day ended almost exactly at zero. It is outside the plan (zoo/PREREG-2026-12-23-PASS3.md), decides nothing and changes no method.
Same ranges, score and dates as dvol_blend_test.py, but a test starts on every day with a DVOL value (from 2021-03-24), not only on Sundays.
Difference = the first method's mean 80% interval score minus the second's; below zero = the first did better. 90% interval: moving blocks of the same
length in time as the weekly tests' (91 days up to 1 month, 182 at 3 months), 2,000 draws, one fixed seed.

Usage:  python3 dvol_weekday_check.py      writes dvol_weekday_check.json (under a minute; run after dvol_blend_test.py)
"""
import sys, os, json, math, datetime as dt
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dvol_blend_test as B   # noqa: E402  (puts zoo/ on the path)
import numpy as np            # noqa: E402

C, DAY = B.C, ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
PAIRS = {"dvol vs page": ("dvol", "page"), "blend vs page": ("blend", "page"), "blend vs dvol": ("blend", "dvol")}


def interval(d, b):
    n = len(d); s = np.random.default_rng(C.SEED).integers(0, n - b + 1, (2000, math.ceil(n / b))); ix = (s[:, :, None] + np.arange(b)).reshape(2000, -1)[:, :n]
    return [float(v) for v in np.percentile(d[ix].mean(1), [5, 95])]


def main():
    D = C.ZD(); dvol = C.from_module(C.load_model("DVOL")); has = np.isfinite(B.dvol_var(D)); first = int(np.argmax(has)); assert has[first:].all() and str(D.days[first]) == "2021-03-24"
    plan = json.load(open(os.path.join(HERE, "dvol_blend_test.json")))["lengths"]; out = {}
    for h in C.NEAR:
        o = list(range(first, D.last - h + 1)); wd = np.array([D.days[t].weekday() for t in o]); live, mix = B.setup(D, h, B.live_var(D, h)), B.setup(D, h, B.blend_var(D, h))
        S = dict(page=B.score(D, o, h, lambda t: B.band(D, t, h, live))[0], blend=B.score(D, o, h, lambda t: B.band(D, t, h, mix))[0], dvol=B.score(D, o, h, lambda t: dvol._band(D, t, h))[0]); assert all(np.isfinite(v).all() for v in S.values())
        out[str(h)] = {}
        for k, (a, b) in PAIRS.items():
            d = S[a] - S[b]; days = {DAY[w]: dict(n=int((wd == w).sum()), diff=float(d[wd == w].mean())) for w in (6, 0, 1, 2, 3, 4, 5)}; r = plan[str(h)]["windows"]["dvol"][k]
            assert days["Sunday"]["n"] == r["n"] and abs(days["Sunday"]["diff"] - r["diff"]) < 1e-12, (h, k, "the Sunday starts are not the planned test")
            ci = interval(d, 182 if h == 90 else 91); out[str(h)][k] = dict(all_days=dict(n=len(d), diff=float(d.mean()), share=float(d.mean() / S[b].mean()), ci90=ci), by_weekday=days, weekdays_better=sum(v["diff"] < 0 for v in days.values()))
            print(f"{h:>2} d {k:<14} every day {d.mean():+.5f} ({d.mean() / S[b].mean():+.1%}) [{ci[0]:+.5f}, {ci[1]:+.5f}] n {len(d)} · better on {out[str(h)][k]['weekdays_better']} of 7 weekday starts · " + " ".join(f"{x[:3]} {v['diff']:+.5f}" for x, v in days.items()), flush=True)
    json.dump(dict(post_hoc=True, made_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), data_end=str(D.days[D.last]), first_start=str(D.days[first]), lengths=out), open(os.path.join(HERE, "dvol_weekday_check.json"), "w"), indent=1)


if __name__ == "__main__": main()
