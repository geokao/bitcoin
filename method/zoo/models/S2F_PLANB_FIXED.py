"""S2F_PLANB_FIXED — stock-to-flow (PlanB), the published coefficients.
Formula: ln(MV) = 3.3 ln(SF) + 14.6, SF = stock / yearly flow, monthly data 2009-12..2019-02, n = 111.
Source: PlanB, mirror https://cryptowords.github.io/modeling-bitcoins-value-with-scarcity
Implementation: MV = CapMrktCurUSD, stock = SplyCur, yearly flow = SplyCur_t - SplyCur_{t-365}, one point per month-end (our
market value starts 2010-07). Forecast: SF at t+h from the issuance schedule (common.supply_fut, 144 blocks/day), price = MV / supply.
A-fixed: ln(MV) = 14.6 + 3.3 ln(SF) as published (2019-03-22); scored only on origins after that date."""
import math
import numpy as np
import common as C
import core

META = dict(id="S2F_PLANB_FIXED", name="Stock-to-flow (fixed 3.3 / 14.6)", author="PlanB", source="https://cryptowords.github.io/modeling-bitcoins-value-with-scarcity",
            family="A", rule="A-fixed", kin="S2F", ours=[], published="2019-03-22", needs=["SplyCur", "BlkCnt"], pool_grid="daily",
            status="implemented",
            check=dict(fit_end="2019-02-28", value=3.3, tolerance=0.15, quantity="slope of ln(market value) on ln(SF), monthly (refit to his data end)",
                       source="https://cryptowords.github.io/modeling-bitcoins-value-with-scarcity",
                       span="The linear regression function: ln(market value) = 3.3 * ln(SF)+14.6 .. can be written as a power law function"))
FIXED = (14.6, 3.3)


def _fees365(D, t): return 0.0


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
    """(index, ln SF, ln MV) at every month-end of the data (fees in the flow for S2I)."""
    if "s2_pts" in D.cache: return D.cache["s2_pts"]
    mc = D.series("CapMrktCurUSD"); out = []
    for i in range(D.last + 1):
        d = D.days[i]
        if (d + C.dt.timedelta(1)).day != 1 or not np.isfinite(mc[i]): continue
        r = ln_sf(D, i, 0, _fees365(D, i))
        if r is None: continue
        out.append((i, r[0], math.log(mc[i])))
    D.cache["s2_pts"] = out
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
