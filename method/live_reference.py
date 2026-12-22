"""Python reference of the live page's maths and its TODAY RULE (README.md). The page's docs/forecaster.js must match it
(twin_test.mjs). Calendar models call core.py; block-clock models call test_planc_trend.py variant T2, rule "144" directly,
so the live page and the tests share one definition.

Usage:
  python3 live_reference.py --data FILE [--end YYYY-MM-DD] [--spot USD --date YYYY-MM-DD --height N] [--json]
    --end: use only the days through that date (a past forecast).
    no --spot: forecast from the last complete day.  --spot + --date (+ --height, else last height + 144/day):
    the live price stands in for today's close per the today rule.
  --zq ENS_VOL=q10,q50,q90 --zq PULL_VOL=...  fixed z quantiles for the ENS_VOL / PULL_VOL bands (pools for those two are
    not built here: they need every past forecast); RW_VOL / RW_PLAIN / RW_TERM quantiles are pooled from the data.
Library use (phase 2 tests): with_provisional, load, ewma_sigmas, pool, point, forecast.
"""
import sys, os, json, math, tempfile, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]   # core.py beside this file (public method/ folder) or one level up
import core
import test_planc_trend as tp   # numpy + scipy; only ols / fit / forecasts / g_fut / Arr are used

POINT_IDS = ["NAIVE", "CYCLE_REPEAT", "C_LINE", "C_PULL", "C_ENS", "C_K75", "B_LINE", "B_PULL", "B_ENS"]
RANGE_IDS = ["RW_VOL", "RW_PLAIN", "RW_TERM", "ENS_VOL", "PULL_VOL"]
RANGE_POINT = {"RW_VOL": "NAIVE", "RW_TERM": "NAIVE", "RW_PLAIN": "NAIVE", "ENS_VOL": "C_ENS", "PULL_VOL": "C_PULL"}
K_CONS = 0.75; MIN_PAIRS = 365; PER_DAY = 144; MAX_GAP = 3; Z_FROM = dt.date(2011, 1, 1); LAM = 0.94
CYCLE, SLOW = 1461, 365   # RW_TERM (UPDATE-2026-12-21.md): days of past swings in its pool, days in its slow average
HZ = [1, 7, 30, 90, 180, 365, 730, 1095, 1826, 2557, 3652]   # shown on the page: 1, 7, 30, 90, 180, 365, 1826, 3652
LONG4 = [180, 365]                                            # error bands (B_ENS): 6 months, 1 year
NEAR = [1, 7, 30, 90]                                         # near-term range builders
TEST_HALF, TEST_ERR = [-0.45, 0.55], {"type": "error", "log10": [-0.19, 0.14], "half": [-0.12, 0.08]}   # stand-ins for the twin check, like TEST_ZQ
TEST_ZQ = [-1.2, 0.0, 1.3]   # fixed stand-in z quantiles for the ENS_VOL / PULL_VOL twin check only (real ones come from params.json)


def complete_days(rows):
    rows = list(rows)
    while rows and not rows[-1].get("BlkCnt"): rows.pop()
    return rows


def with_provisional(rows, spot, today, tip=None):
    """THE TODAY RULE. rows = Coin Metrics daily rows; today = date. Returns (rows, provisional, gap, tip)."""
    base = complete_days(rows)
    last = dt.date.fromisoformat(base[-1]["time"][:10]); g = (today - last).days
    cum = sum(int(r["BlkCnt"] or 0) for r in base)
    if g < 1 or g > MAX_GAP or not (spot and spot > 0): return base, False, g, cum
    top = cum + PER_DAY * g if not tip or tip <= 0 else max(int(round(tip)), cum)
    B = top - cum; out = list(base)
    for j in range(1, g + 1):
        out.append({"time": str(last + dt.timedelta(j)), "PriceUSD": spot if j == g else None,
                    "BlkCnt": math.floor(B * j / g) - math.floor(B * (j - 1) / g)})
    return out, True, g, top


def load(rows):
    """core.Data needs a file path: write the rows to a temp file (as test_planc_trend.truncated does)."""
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump({"data": rows}, f); f.close()
    try: return core.Data(f.name)
    finally: os.unlink(f.name)


class Ctx:
    def __init__(self, D, t, tc=None):
        self.D, self.t, self.tc = D, t, (t if tc is None else tc)
        self._A = None; self._p = None

    def block(self):
        if self._A is None:
            self._A = tp.Arr(self.D); self._p = tp.fit(self._A, "T2", self.t)
        return self._A, self._p


def point(c, mid, h, pair_rule=True):
    D, t = c.D, c.t
    pairs_ok = (t + 1 - h) >= MIN_PAIRS
    if mid == "NAIVE": return core.f_naive(D, t)(h)
    if mid == "CYCLE_REPEAT": return core.f_bitbo(D, t)(h)
    if mid == "C_LINE": return core.f_trend(D, t)(h)
    if mid == "C_PULL":
        if pair_rule and not pairs_ok: return None
        return core.f_revert(D, t, [h])(h)
    if mid == "C_ENS":
        echo = core.f_replay(D, t, damp=True)(h)
        if echo is None: return None
        pull = point(c, "C_PULL", h, pair_rule)
        return None if pull is None else (echo + pull) / 2
    if mid == "C_K75":
        a, n = D.fit(t); T0 = core.trend_at(D, a, n, t, 0)
        return T0 + K_CONS * (core.trend_at(D, a, n, t, h) - T0)
    if mid in ("B_LINE", "B_PULL", "B_ENS"):
        A, p = c.block()
        if mid == "B_LINE": return tp.g_fut(A, "T2", p, t, h, "144")
        if pair_rule and not pairs_ok: return None
        pull, echo = tp.forecasts(A, "T2", p, t, [h], "144")[h]
        if mid == "B_PULL": return pull
        return None if echo is None else (pull + echo) / 2
    raise ValueError(mid)


def ewma_sigmas(D, lam, upto):
    """EWMA of daily log10 returns; seed = variance (mean removed, /30) of returns 1..30 at index 30. Explicit loops = forecaster.js."""
    out = [None] * (upto + 1)
    if upto < 30: return out
    s = 0.0
    for i in range(1, 31): s += D.y[i] - D.y[i - 1]
    mean = s / 30; v = 0.0
    for i in range(1, 31):
        dv = (D.y[i] - D.y[i - 1]) - mean; v += dv * dv
    v = v / 30; out[30] = math.sqrt(v)
    for i in range(31, upto + 1):
        r = D.y[i] - D.y[i - 1]; v = lam * v + (1 - lam) * r * r; out[i] = math.sqrt(v)
    return out


def quantiles(xs, ps):
    a = sorted(xs); return [a[math.floor(p * (len(a) - 1))] for p in ps]


def term_scales(D, h, upto, lam=LAM, slow=SLOW):
    """RW_TERM's s(i) = sqrt(h v): v = the slow variance (mean squared daily return over `slow` days) plus the share k of the gap
    to the EWMA variance that is left if it closes by lam a day, an assumption, averaged over h days (None before both exist)."""
    sig = ewma_sigmas(D, lam, upto); cs = [0.0] * (upto + 1); k = (1 - lam ** h) / (h * (1 - lam)); out = [None] * (upto + 1)
    for i in range(1, upto + 1): r = D.y[i] - D.y[i - 1]; cs[i] = cs[i - 1] + r * r
    for i in range(slow, upto + 1): v = (cs[i] - cs[i - slow]) / slow; out[i] = math.sqrt(h * (v + k * (sig[i] * sig[i] - v)))
    return out


def term_pool(D, h, tc, s, cycle=CYCLE):
    """z = move over h days / s(u), for the past days u from tc - cycle to tc - h (never before 2011, never before s exists)"""
    return [(D.y[u + h] - D.y[u]) / s[u] for u in range(max(D.idx(Z_FROM), tc - cycle), tc - h + 1) if s[u] is not None]


def pool(D, kind, h, tc, lam=LAM):
    if kind == "term": return term_pool(D, h, tc, term_scales(D, h, tc, lam))
    u0 = D.idx(Z_FROM); sig = ewma_sigmas(D, lam, tc) if kind == "z" else None
    return [(D.y[u + h] - D.y[u]) / (sig[u] * math.sqrt(h)) if kind == "z" else D.y[u + h] - D.y[u] for u in range(u0, tc - h + 1)]


def forecast(c, spec, h, lam=LAM):
    mid = spec["model"]
    p = point(c, RANGE_POINT[mid], h, pair_rule=False) if mid in RANGE_IDS else point(c, mid, h)
    out = {"point": p, "lo": None, "hi": None, "lo50": None, "hi50": None, "sigma": None}; u = 1.0      # u: one unit of the band in log10
    b = spec.get("band")
    if p is None or not b: return out
    if b["type"] == "error": out["lo"], out["hi"] = p + b["log10"][0], p + b["log10"][1]
    elif b["type"] == "return": out["lo"], out["hi"] = p + b["q"][0], p + b["q"][2]
    elif b["type"] == "term":      # sigma = the one-day equivalent, s / sqrt(h)
        s = term_scales(c.D, h, c.tc, lam, b["slow"])[c.tc]
        u = s; out["sigma"] = s / math.sqrt(h); out["lo"] = p + s * b["q"][0]; out["hi"] = p + s * b["q"][2]
    elif b["type"] == "z":
        sig = ewma_sigmas(c.D, lam, c.tc)[c.tc]
        u = sig * math.sqrt(h); out["sigma"] = sig; out["lo"] = p + sig * math.sqrt(h) * b["q"][0]; out["hi"] = p + sig * math.sqrt(h) * b["q"][2]
    if b.get("half"): out["lo50"], out["hi50"] = p + u * b["half"][0], p + u * b["half"][1]      # the 50% range
    return out


def dollars(v): return None if v is None else math.floor(10 ** v + 0.5)


def run(path, spot=None, date=None, height=None, zq=None, hz=HZ, end=None):
    rows = json.load(open(path))["data"]
    if end: rows = [r for r in rows if r["time"][:10] <= end]
    if spot is not None:
        rows, prov, gap, tip = with_provisional(rows, spot, dt.date.fromisoformat(date), height)
    else:
        rows, prov, gap, tip = complete_days(rows), False, 0, None
    D = load(rows); t = len(D.days) - 1; tc = t - gap if prov else t
    c = Ctx(D, t, tc)
    out = {"t_date": str(D.days[t]), "tc_date": str(D.days[tc]), "provisional": prov, "gap": gap, "price": D.P[t],
           "height": D.height[t], "s0": str(D.days[D.window_start(t)]), "points": {}, "ranges": {}, "pools": {}}
    for mid in POINT_IDS:
        out["points"][mid] = {str(h): point(c, mid, h) for h in hz}
    qs = {}; QS = [0.1, 0.5, 0.9, 0.25, 0.75]            # the last two: the 50% range
    for h in NEAR:
        qs[("RW_VOL", h)] = quantiles(pool(D, "z", h, tc), QS)
        qs[("RW_PLAIN", h)] = quantiles(pool(D, "return", h, tc), QS)
        qs[("RW_TERM", h)] = quantiles(pool(D, "term", h, tc), QS)
        out["pools"][str(h)] = {m: qs[(m, h)] for m in ("RW_VOL", "RW_PLAIN", "RW_TERM")}
    zq = dict({"ENS_VOL": TEST_ZQ, "PULL_VOL": TEST_ZQ}, **(zq or {}))
    for mid in RANGE_IDS:
        out["ranges"][mid] = {}
        for h in NEAR:
            if mid in ("RW_VOL", "RW_PLAIN"): band = {"type": "z" if mid == "RW_VOL" else "return", "q": qs[(mid, h)]}
            elif mid == "RW_TERM": band = {"type": "term", "q": qs[(mid, h)], "slow": SLOW}
            else: band = {"type": "z", "q": zq[mid]}
            band["half"] = qs[(mid, h)][3:] if (mid, h) in qs else TEST_HALF
            out["ranges"][mid][str(h)] = forecast(c, {"model": mid, "band": band}, h)
    out["ranges"]["B_ENS"] = {str(h): forecast(c, {"model": "B_ENS", "band": TEST_ERR}, h) for h in LONG4}
    out["sigma"] = ewma_sigmas(D, LAM, tc)[tc]
    return out


if __name__ == "__main__":
    a = sys.argv
    g = lambda k, f=str: f(a[a.index(k) + 1]) if k in a else None
    zq = {}
    for i, v in enumerate(a):
        if v == "--zq": k, q = a[i + 1].split("="); zq[k] = [float(x) for x in q.split(",")]
    res = run(g("--data"), g("--spot", float), g("--date"), g("--height", int), zq, end=g("--end"))
    if "--json" in a: print(json.dumps(res))
    else:
        print(f"origin {res['t_date']} (complete days through {res['tc_date']}) price ${res['price']:,.2f} height {res['height']}")
        for mid, hs in res["points"].items():
            print(f"  {mid:13s}", "  ".join(f"{h}d:{'-' if v is None else format(dollars(v), ',')}" for h, v in hs.items()))
