"""S2FX — stock-to-flow cross-asset model (PlanB), the published coefficients.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): MV = exp(12.7598) x S2F^4.1167 (fitted across gold, silver and bitcoin "phases"; dated 2020-04-27).
Source: PlanB, https://medium.com/@100trillionUSD/bitcoin-stock-to-flow-cross-asset-model-50d260f12cb5
Implementation: ln(MV) = 12.7598 + 4.1167 ln(SF), SF = SplyCur / (SplyCur_t - SplyCur_(t-365)) as S2F_PLANB; forecast SF at t+h
from the issuance schedule, price = MV / supply. A-fixed: scored only on origins after 2020-04-27; the coefficients come from a
secondary description and could not be checked against the source (unverified, shown only). Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="S2FX", name="Stock-to-flow cross-asset (fixed exp(12.7598) SF^4.1167)", author="PlanB",
            source="https://medium.com/@100trillionUSD/bitcoin-stock-to-flow-cross-asset-model-50d260f12cb5", family="A", rule="A-fixed",
            kin="S2F", ours=[], published="2020-04-27", needs=["SplyCur", "BlkCnt"], pool_grid="daily", status="implemented", check=None,
            check_none_reason="coefficients from a secondary description; not confirmed against the source", source_verified=False)
FIXED = (12.7598, 4.1167)
WINDOW = 365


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
