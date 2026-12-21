"""S2F_463D — 463-day stock-to-flow, coefficients refit walk-forward.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): SF463 = Supply / annualized 463-day issuance; deflection = P / P_S2F.
Source: Glassnode / PlanB, https://studio.glassnode.com/metrics?a=BTC&m=indicators.StockToFlowRatio
Implementation: SF463 = SplyCur_t / ((SplyCur_t - SplyCur_(t-463)) x 365/463); price model ln(MV) = a + b ln(SF463) refit by OLS
on month-end points <= origin (>= 24 months), MV = CapMrktCurUSD, as S2F_PLANB with the 463-day flow. Forecast: supply at t+h from
the issuance schedule (common.supply_fut, 144 blocks/day), price = MV / supply. No published figure: unverified, shown only. Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="S2F_463D", name="Stock-to-flow, 463-day flow (refit)", author="Glassnode; PlanB",
            source="https://studio.glassnode.com/metrics?a=BTC&m=indicators.StockToFlowRatio", family="A", rule="A-wf", kin="S2F", ours=[],
            published="2026-12-21", needs=["CapMrktCurUSD", "SplyCur", "BlkCnt"], pool_grid="daily", status="implemented", check=None,
            check_none_reason="no figure published by the source was available", source_verified=False)
FIXED = None
WINDOW = 463


def _sply(D):
    if "sply_rows" not in D.cache:
        D.cache["sply_rows"] = {o: v for o, v, a in D.rows("SplyCur")}
    return D.cache["sply_rows"]


def _supply(D, t, s):
    """Supply s days after origin t (s may be negative): actual SplyCur for dates <= the origin, schedule projection after."""
    if s <= 0:
        return _sply(D).get(D.days[t] + C.dt.timedelta(s))
    return C.supply_fut(D, t, s)


def ln_sf(D, t, s):
    a = _supply(D, t, s); b = _supply(D, t, s - WINDOW)
    if a is None or b is None or a - b <= 0: return None
    return math.log(a / ((a - b) * 365.0 / WINDOW)), a


def _month_points(D):
    """(index, ln SF, ln MV) at every month-end of the data."""
    if ("s2_pts", META["id"]) in D.cache: return D.cache[("s2_pts", META["id"])]
    mc = D.series("CapMrktCurUSD"); out = []
    for i in range(D.last + 1):
        d = D.days[i]
        if (d + C.dt.timedelta(1)).day != 1 or not np.isfinite(mc[i]): continue
        r = ln_sf(D, i, 0)
        if r is None: continue
        out.append((i, r[0], math.log(mc[i])))
    D.cache[("s2_pts", META["id"])] = out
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
    r = ln_sf(D, t, h)
    if r is None: return None
    a, b = ab; lnsf, sup = r
    return (a + b * lnsf) / math.log(10) - math.log10(sup)
