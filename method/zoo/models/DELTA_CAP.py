"""DELTA_CAP — Delta price, under the generic B-anchor rule.
Formula: delta cap = realized cap - average cap, average cap = running mean of market cap (here from 2010-07-18);
realized cap = market cap / MVRV. Anchor price = delta cap / supply (undefined where <= 0).
Source: https://woobull.com/introducing-bitcoin-delta-cap-and-delta-price/
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day)."""
import math
import numpy as np
import common as C

META = dict(id="DELTA_CAP", name="Delta price", author="D. Woo", source="https://woobull.com/introducing-bitcoin-delta-cap-and-delta-price/", family="B", rule="B-anchor", kin="REALIZED", ours=[],
            published="2026-12-21", needs=["PriceUSD", "CapMVRVCur", "SplyCur", "IssTotNtv", "CapMrktCurUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only")


def anchor(D):
    mc = D.series("CapMrktCurUSD"); sp = D.series("SplyCur")
    avg = np.cumsum(np.nan_to_num(mc)) / np.cumsum(np.isfinite(mc).astype(float))
    dc = mc / D.mvrv - avg
    return np.where(dc > 0, dc / sp, np.nan)
