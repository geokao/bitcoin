"""AVG_PRICE — Average cap / average price, under the generic B-anchor rule.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): Average Cap_t = (1/t) sum_i MarketCap_i; Average Price = Average Cap / Supply.
Source: D. Puell and W. Woo, https://medium.com/@kenoshaking/bitcoin-delta-capitalization-1d51a7b256b4
Implementation: market cap = CapMrktCurUSD, running mean from its first day (2010-07-18), supply = SplyCur. TOP_CAP is 35 x this
anchor, so the two differ only by the constant log10(35) under the B-anchor rule.
Rule (PROTOCOL § 5 B-anchor, in common.b_anchor): forecast = log10 A_t + g_t h + rho_h (r_t - m_t), r = log10(P/A), h <= 365 only.
This file defines only the anchor A (USD, daily, data <= each day). Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="AVG_PRICE", name="Average price (average cap / supply)", author="D. Puell; W. Woo",
            source="https://medium.com/@kenoshaking/bitcoin-delta-capitalization-1d51a7b256b4", family="B", rule="B-anchor", kin="REALIZED", ours=[], published="2026-12-21", needs=["PriceUSD", "CapMrktCurUSD", "SplyCur"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only", source_verified=False)


def anchor(D):
    mc = D.series("CapMrktCurUSD"); sp = D.series("SplyCur")
    avg = np.cumsum(np.nan_to_num(mc)) / np.cumsum(np.isfinite(mc).astype(float))
    return avg / sp
