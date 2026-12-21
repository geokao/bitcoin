"""MVRV_EXTREME_BANDS — MVRV extreme-deviation pricing bands, centre band (k = 0), under the generic B-anchor rule.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): Band_k = (cummean(MVRV) + k cumstd(MVRV)) x Realized Price, k in {-1, -0.5, 0, 0.5, 1}; expanding statistics.
Source: Glassnode, https://studio.glassnode.com/charts/market.Mvrv
Implementation: realized price = PriceUSD / CapMVRVCur; centre band A = expanding mean of MVRV over days <= t x realized price
(only the centre band is run; the k = +-0.5, +-1 bands scale it by 1 + k cumstd/cummean, which changes over time).
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day). Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="MVRV_EXTREME_BANDS", name="MVRV deviation bands, centre (mean MVRV x realized price)", author="Glassnode",
            source="https://studio.glassnode.com/charts/market.Mvrv", family="B", rule="B-anchor", kin="REALIZED", ours=[], published="2026-12-21", needs=["PriceUSD", "CapMVRVCur"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only", source_verified=False)


def anchor(D):
    ratio = D.mvrv; ok = np.isfinite(ratio)
    mean = np.cumsum(np.where(ok, ratio, 0.0)) / np.maximum(np.cumsum(ok.astype(float)), 1.0)
    return np.where(ok, D.P / ratio * mean, np.nan)
