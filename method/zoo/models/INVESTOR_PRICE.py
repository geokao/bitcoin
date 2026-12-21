"""INVESTOR_PRICE — Investor cap / investor price, under the generic B-anchor rule.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): Investor Cap = Realized Cap - Thermocap; Investor Price = Investor Cap / Supply.
Source: D. Puell (ARK Invest) and Glassnode, https://studio.glassnode.com/metrics?a=BTC&m=mining.Thermocap
Implementation: realized cap = CapMrktCurUSD / CapMVRVCur; thermocap = running sum of IssTotNtv x PriceUSD from the first priced day
(2010-07-18), as THERMOCAP; supply = SplyCur. Days where investor cap <= 0 are undefined.
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day). Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="INVESTOR_PRICE", name="Investor price ((realized cap - thermocap) / supply)", author="D. Puell; Glassnode",
            source="https://studio.glassnode.com/metrics?a=BTC&m=mining.Thermocap", family="B", rule="B-anchor", kin="REALIZED", ours=[], published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "CapMrktCurUSD", "IssTotNtv", "SplyCur"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only", source_verified=False)


def anchor(D):
    rc = D.series("CapMrktCurUSD") / D.mvrv
    thermo = np.cumsum(np.nan_to_num(D.series("IssTotNtv")) * D.P)
    ic = rc - thermo
    return np.where(ic > 0, ic / D.series("SplyCur"), np.nan)
