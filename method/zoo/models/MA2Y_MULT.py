"""MA2Y_MULT — 2-year moving-average multiplier, lower line (730-day SMA), under the generic B-anchor rule.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): lower = SMA730(P); upper = 5 x SMA730(P).
Source: P. Swift, https://www.lookintobitcoin.com/charts/2-year-moving-average-multiplier/
Implementation: anchor A = 730-day simple moving average of PriceUSD (the 5x line differs by a constant offset under the rule).
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day). Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="MA2Y_MULT", name="2-year MA multiplier (730-day SMA)", author="P. Swift",
            source="https://www.lookintobitcoin.com/charts/2-year-moving-average-multiplier/", family="B", rule="B-anchor", kin="MA_LONG", ours=[], published="2026-12-21", needs=["PriceUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only", source_verified=False)


def anchor(D):
    return C.sma(D.P, 730)
