"""BPT_BANDS — Bitcoin Price Temperature, under the generic B-signal rule.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): BPT = (P - SMA1460(P)) / StdDev1460(P); bands P_k = SMA1460 + k StdDev1460.
Source: as the secondary description gives it (attributed to "Dilution-proof"; that description itself flags the attribution and URL as doubtful),
https://medium.com/coinmonks/bitcoin-price-temperature-bands-d17695e164ea
Implementation: x = BPT with a 1,460-day trailing mean and population standard deviation of PriceUSD (prefix sums, causal).
Rule (PROTOCOL § 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
This file defines only the signal x (daily, data usable by each day). Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="BPT_BANDS", name="Bitcoin Price Temperature", author="(attribution unverified)",
            source="https://medium.com/coinmonks/bitcoin-price-temperature-bands-d17695e164ea", family="B", rule="B-signal", kin="MA_LONG", ours=[], published="2026-12-21", needs=["PriceUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only", source_verified=False)


def signal(D):
    m = C.sma(D.P, 1460); m2 = C.sma(D.P * D.P, 1460)
    sd = np.sqrt(np.maximum(m2 - m * m, 0.0))
    return np.where(sd > 0, (D.P - m) / sd, np.nan)
