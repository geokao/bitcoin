"""The 100-week EMA cycle map (PlanC, https://x.com/TheRealPlanC/status/2135139616042709447, December 21, 2026) as a forecaster.

The source is a cycle-low tracker: a 100-week EMA, a line 50% below it, and a progress gauge. It states no price forecast, so it is
tested the way this project tests every average and every indicator (zoo/PROTOCOL.md section 5). Fixed before any score was computed:
  EMA100W       the EMA as an anchor: the price closes its gap to the average at the pace seen so far (rule B-anchor)
  EMA100W_GAP   log10(price / EMA) as a signal that corrects the page's forecast (rule B-signal)
  CYCLE_MAP     the progress gauge as a signal (rule B-signal). Gauge = 0.3 x days below / average days + 0.3 x days 30%+ below / average
                days + 0.3 x recovery from the low + 0.1 x days held above / 60, each capped at 1 (inferred from the figures printed in the
                source's video). The averages use only cycles finished by each date; the source's use all three, which nobody had then.
  Also tried, and added to the luck test: the other averages the source compares (730-day EMA, 100-week SMA) as anchor and as signal.
Dates, scores and the bar: weekly tests from July 10, 2016 and CHALLENGE-RULES.md (challenge_gate.py). Indicators never count as rivals.

Usage: python3 ema100_test.py check | depth | score [length ...]        (score writes ema100_test.json when all six lengths run)
"""
import sys, os, json, types, datetime as dt, multiprocessing as mp
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import challenge_gate as G   # noqa: E402
C, R, N, np = G.C, G.R, G.N, G.np
SRC = "https://x.com/TheRealPlanC/status/2135139616042709447"
HIS = [("2014-11-10", 375), ("2015-04-01", 343), ("2015-08-22", 313), ("2015-12-26", 315), ("2018-12-10", 5782), ("2019-05-02", 5257), ("2020-09-10", 8210), ("2022-08-10", 33718),
       ("2022-12-30", 28708), ("2023-05-21", 27658), ("2023-10-11", 27721), ("2024-10-29", 48679), ("2026-03-10", 83965), ("2026-07-31", 79048)]
DEPTH = [("2015-01-14", 51.9), ("2018-12-15", 44.9), ("2022-11-09", 48.3), ("2026-12-05", 44.5)]


def wema(D, n):
    """EMA of n weekly closes (weeks end Sunday, UTC) with the open week's latest price included, so it uses only data up to each day"""
    p, a, v, out = D.P, 2 / (n + 1), None, np.full(len(D.P), np.nan)
    for t in range(int(np.argmax(np.isfinite(p))), len(p)):
        v = p[t] if v is None else v; out[t] = v + a * (p[t] - v)
        if D.days[t].weekday() == 6: v = out[t]
    return out


def dema(D, n):
    p, a, v, out = D.P, 2 / (n + 1), None, np.full(len(D.P), np.nan)
    for t in range(int(np.argmax(np.isfinite(p))), len(p)): v = p[t] if v is None else v + a * (p[t] - v); out[t] = v
    return out


def gauge(D, e=None):
    """walk-forward progress gauge; nan until one cycle (100+ days below) has finished"""
    e = wema(D, 100) if e is None else e; g = D.P / e - 1; out = np.full(len(g), np.nan); done = []; below = deep = held = 0; low = 0.0; on = False
    for t in range(D.idx(dt.date(2014, 1, 1)), len(g)):
        if g[t] < 0:
            if not on: on, below, deep, low = True, 0, 0, 0.0
            below += 1; deep += g[t] <= -.30; low = min(low, g[t]); held = 0
        elif on:
            held += 1
            if held >= 60:
                on = False
                if below >= 100: done.append((below, max(deep, 1)))
        if done:
            a, b = np.mean(done, axis=0); out[t] = (.3 * min(1, below / a) + .3 * min(1, deep / b) + .3 * min(1, max(0, 1 - g[t] / low)) + .1 * held / 60) if on else 0.0
    return out


def model(i, rule, f):
    m = types.SimpleNamespace(META=dict(id=i, name=i, author="PlanC", source=SRC, family="B", rule=rule, kin="MA_LONG", ours=[], published="2026-12-21", needs=["PriceUSD"], pool_grid="daily", status="implemented"))
    setattr(m, "anchor" if rule == "B-anchor" else "signal", f); return C.from_module(m)


AVG = {"EMA100W": lambda D: wema(D, 100), "EMA730D": lambda D: dema(D, 730), "SMA100W": lambda D: C.sma(D.P, 700)}
def models():
    a = {i: model(i, "B-anchor", f) for i, f in AVG.items()}; s = {i + "_GAP": model(i + "_GAP", "B-signal", lambda D, f=f: np.log10(D.P / f(D))) for i, f in AVG.items()}
    return {**a, **s, "CYCLE_MAP": model("CYCLE_MAP", "B-signal", gauge)}
MAIN = ("EMA100W", "EMA100W_GAP", "CYCLE_MAP")


def one(h):
    D = C.ZD(); res = json.load(open(os.path.join(N.ZOO, "results.json"))); M = models(); o = R.origins_for(D, "W16", h); Ls = G.page_losses(D, h, o); out = []
    T = {i: R.losses(D, m, h, o)[0] for i, m in M.items()}
    for i in M:
        m = np.isfinite(T[i]) & np.isfinite(Ls); n = int(m.sum())
        if not n: out.append(dict(length=h, model=i, n=0)); continue
        I, b = G.leads(T[i][m], Ls[m], C.master_draws(n, h), h); row = dict(length=h, model=i, n=n, score=C.agg(T[i][m], h), page=C.agg(Ls[m], h), diff=-I, ci90=[float(x) for x in np.quantile(-b, [.05, .95])])
        row["bin"] = "clearly worse" if row["ci90"][0] > 0 else "lower" if row["diff"] < 0 else "tied"
        if i in MAIN: row["gate"] = G.judge(D, M[i], h, res, [M[k] for k in M if k != i])
        out.append(row)
    return out


def check(D):
    e = wema(D, 100); w = max(abs(e[D.idx(dt.date.fromisoformat(d))] / v - 1) for d, v in HIS); dd = [round(float(100 * (1 - D.P[D.idx(dt.date.fromisoformat(d))] / e[D.idx(dt.date.fromisoformat(d))])), 1) for d, _ in DEPTH]
    t = D.idx(dt.date(2022, 10, 1)); cut = C.ZD(cut="2022-10-01"); assert np.array_equal(wema(cut, 100)[:t + 1], e[:t + 1], equal_nan=True) and np.array_equal(gauge(cut)[:t + 1], gauge(D)[:t + 1], equal_nan=True), "look-ahead"
    bad = max(abs(dema(D, 600)[D.idx(dt.date.fromisoformat(d))] / v - 1) for d, v in HIS); assert w < .002 < bad and dd == [x for _, x in DEPTH], (w, bad, dd)
    print(f"14 printed averages rebuilt to within {w:.2%} (a 600-day EMA misses by up to {bad:.0%}); depths at the four lows {dd}; no look-ahead"); return e


def depth(D):
    """is 100 weeks special? spread of the depth at the four lows for every EMA and SMA length from 30 to 208 weeks"""
    ts = [D.idx(dt.date.fromisoformat(d)) for d, _ in DEPTH]; out = {}
    for nm, f in (("EMA", lambda n: wema(D, n)), ("SMA", lambda n: C.sma(D.P, 7 * n))):
        r = []
        for n in range(30, 209, 2): e = f(n); g = [100 * (1 - D.P[t] / e[t]) for t in ts]; r.append((float(np.std(g, ddof=1)), n, [round(float(x), 1) for x in g]))
        r = [x for x in r if np.isfinite(x[0])]; r.sort(); near = [x[1] for x in r if x[0] < r[0][0] + 1]; out[nm] = dict(sd_100=next(x[0] for x in r if x[1] == 100), rank_100=[x[1] for x in r].index(100) + 1, tried=len(r), best_weeks=r[0][1], best_sd=r[0][0], within_a_point=[min(near), max(near)]); print(nm, "best", r[:3], "| rank of 100:", [k + 1 for k, x in enumerate(r) if x[1] == 100], "of", len(r), "| within 1 point of the best:", min(x[1] for x in r if x[0] < r[0][0] + 1), "to", max(x[1] for x in r if x[0] < r[0][0] + 1))
    e = wema(D, 100); out.update(average_now=float(e[-1]), half=float(e[-1] / 2), price=float(D.P[-1]), below=float(100 * (1 - D.P[-1] / e[-1])))
    print("average now", round(e[-1]), "50% below", round(e[-1] / 2), "price", round(D.P[-1]), "gap", round(100 * (D.P[-1] / e[-1] - 1), 1), "gauge, walk-forward", round(100 * gauge(D)[-1], 1))
    for k in range(1, 4): p = np.mean([x for _, x in DEPTH[:k]]); print(f"depth foretold from the {k} earlier low(s): {p:.1f}% below, real {DEPTH[k][1]}% ({DEPTH[k][0][:4]})")
    return out


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "check"
    if a in ("check", "depth"): D = C.ZD(); check(D); depth(D) if a == "depth" else None; sys.exit()
    hs = [int(x) for x in sys.argv[2:]] or list(G.LENGTHS); check(C.ZD())
    with mp.get_context("fork").Pool(min(6, len(hs))) as p: rows = [r for x in p.imap(one, hs) for r in x]
    for r in rows: print(r["length"], f"{r['model']:12s}", "n", r["n"], *( [f"score {r['score']:.4f} page {r['page']:.4f} diff {r['diff']:+.4f} [{r['ci90'][0]:+.4f}, {r['ci90'][1]:+.4f}] {r['bin']}"] if r["n"] else []), "|", r.get("gate", ""))
    if hs == list(G.LENGTHS): json.dump(dict(source=SRC, data_end=str(C.ZD().days[-1]), depth=depth(C.ZD()), rows=rows), open(os.path.join(HERE, "ema100_test.json"), "w"), indent=1)
