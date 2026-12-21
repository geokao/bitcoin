"""S2I — stock-to-income: stock-to-flow with transaction fees in the flow.
Formula: S2F with fees in flow; MA365 of subsidy + fees (Bitbo description); regression coefficients not stated.
Source: https://stocktoincome.com ; Bitbo https://charts.bitbo.io/stock-to-income/
Implementation: S2I = SplyCur / (yearly issuance + yearly fees in BTC) = stock / (365 x MA365(subsidy + fees)); ln(MV) = a + b ln(S2I)
refit by OLS on month-end points <= origin, as S2F_PLANB. Forecast: issuance from the schedule; fees held at their trailing
365-day total at the origin (the source gives no fee projection: this is the no-change assumption)."""
import math
import numpy as np
import common as C
import core

META = dict(id="S2I", name="Stock-to-income (refit)", author="stocktoincome.com", source="https://charts.bitbo.io/stock-to-income/",
            family="A", rule="A-wf", kin="S2F", ours=[], published="2026-12-21", needs=["CapMrktCurUSD", "SplyCur", "FeeTotNtv", "BlkCnt"],
            pool_grid="daily", status="implemented", check=None, check_none_reason="no regression coefficient or dated value found (stocktoincome.com not fetched)")
FIXED = None


def _fees365(D, t):
    if "fee365" not in D.cache:
        f = {a: v for o, v, a in D.rows("FeeTotNtv")}          # keyed by the date each value is usable (lag 0)
        ds = sorted(f); cum = {}; s = 0.0
        for d in ds: s += f[d]; cum[d] = s
        D.cache["fee365"] = cum
    cum = D.cache["fee365"]; d = D.days[t]; a = cum.get(d); b = cum.get(d - C.dt.timedelta(365), 0.0)
    return 0.0 if a is None else a - b


def _sply(D):
    if "sply_rows" not in D.cache:
        D.cache["sply_rows"] = {o: v for o, v, a in D.rows("SplyCur")}
    return D.cache["sply_rows"]


def _supply(D, t, s):
    """Supply s days after origin t (s may be negative): actual SplyCur for dates <= the origin, schedule projection after."""
    if s <= 0:
        return _sply(D).get(D.days[t] + C.dt.timedelta(s))
    return C.supply_fut(D, t, s)


def ln_sf(D, t, s, fees=0.0):
    a = _supply(D, t, s); b = _supply(D, t, s - 365)
    if a is None or b is None or a - b + fees <= 0: return None
    return math.log(a / (a - b + fees)), a


def _month_points(D):
    """(index, ln S2I, ln MV) at every month-end of the data (fees in the flow). Own cache key: S2F_PLANB's points have no fees."""
    if "s2i_pts" in D.cache: return D.cache["s2i_pts"]
    mc = D.series("CapMrktCurUSD"); out = []
    for i in range(D.last + 1):
        d = D.days[i]
        if (d + C.dt.timedelta(1)).day != 1 or not np.isfinite(mc[i]): continue
        r = ln_sf(D, i, 0, _fees365(D, i))
        if r is None: continue
        out.append((i, r[0], math.log(mc[i])))
    D.cache["s2i_pts"] = out
    return out


def _fitab(D, t):
    pts = [p for p in _month_points(D) if p[0] <= t]
    k = len(pts)
    def f():
        if k < 24: return None
        x = np.array([p[1] for p in pts]); y = np.array([p[2] for p in pts])
        b, a = np.polyfit(x, y, 1); return float(a), float(b)
    return C.per_origin(D, ("S2", META["id"]), k, f)


def fn(D, t, h):
    ab = FIXED or _fitab(D, t)
    if ab is None: return None
    r = ln_sf(D, t, h, _fees365(D, t))
    if r is None: return None
    a, b = ab; lnsf, sup = r
    return (a + b * lnsf) / math.log(10) - math.log10(sup)


def check_value(D, t):
    ab = _fitab(D, t); return None if ab is None else ab[1]
