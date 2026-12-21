"""METCALFE_ADDR — Metcalfe value from active addresses.
Formula (as commonly stated; no primary source confirmed): MV = k * N^beta, N = active addresses (beta ~ 2); fit k, beta walk-forward.
Source: Metcalfe's law applied to bitcoin (no primary source for this exact form; see Peterson 2018 for a wallet-count variant).
Implementation: OLS of log10 CapMrktCurUSD on log10 AdrActCnt over daily data <= origin; forecast: N held at its value at the
origin (no projection is stated), price = MV / supply projected by the issuance schedule."""
import math
import numpy as np
import common as C
import core

META = dict(id="METCALFE_ADDR", name="Metcalfe value on active addresses", author="(textbook Metcalfe form)",
            source="https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3356098", family="A", rule="A-wf", kin="NETWORK", ours=[],
            published="2026-12-21", needs=["CapMrktCurUSD", "AdrActCnt", "SplyCur", "BlkCnt"], pool_grid="daily", status="implemented",
            check=None, check_none_reason="the only primary source fits wallet counts, a different series; not a fair check")


def _prep(D):
    if "met" in D.cache: return D.cache["met"]
    mc = D.series("CapMrktCurUSD"); n = D.series("AdrActCnt")
    ok = np.isfinite(mc) & np.isfinite(n) & (mc > 0) & (n > 0)
    x = np.where(ok, np.log10(np.where(ok, n, 1.0)), 0.0); y = np.where(ok, np.log10(np.where(ok, mc, 1.0)), 0.0)
    S = dict(n=np.cumsum(ok.astype(float)), x=np.cumsum(x), y=np.cumsum(y), xx=np.cumsum(x * x), xy=np.cumsum(x * y))
    D.cache["met"] = (ok, x, S)
    return D.cache["met"]


def fn(D, t, h):
    ok, x, S = _prep(D)
    m = S["n"][t]
    if m < 365 or not ok[t]: return None
    sx, sy, sxx, sxy = S["x"][t], S["y"][t], S["xx"][t], S["xy"][t]
    b = (m * sxy - sx * sy) / (m * sxx - sx * sx); a = (sy - b * sx) / m
    sup = C.supply_fut(D, t, h)
    if sup is None: return None
    return a + b * x[t] - math.log10(sup)
