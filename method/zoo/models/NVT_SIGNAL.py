"""NVT_SIGNAL — NVT Signal (network value over the 90-day average of on-chain transfer value), under the generic B-signal rule.
Formula (as the sources state it): market capitalization / 90-day moving average of the daily transaction volume in US dollars.
Sources: D. Kalichkin, "Rethinking Network Value to Transactions (NVT) Ratio", February 2018 (the page refused automated reading on
2026-12-23); the formula as given by Glassnode ("uses a 90 day moving average of daily transfer volume as the denominator") and
Blockchain.com (proposed "by Dmitry Kalichkin in 2018 as a refinement of Willy Woo's NVT ratio"). Woo's own 2017 article takes the volume from
blockchain.info: "Estimation of daily on-chain transaction value provided by blockchain.info".
Data: Coin Metrics CapMrktCurUSD; blockchain.info estimated-transaction-volume-usd (free, daily from 2010-08-28; its estimate leaves out
coins returned to the sender as change), usable 15 days after its date, the delay seen on 2026-12-23 (Amendment A3 (c)); a missing day keeps the
last value (the harness's own rule).
Implementation: x = log10(CapMrktCurUSD / SMA_90(TxVolUSD)); the log because it is a ratio of two dollar amounts, as MVRV.
Rule (PROTOCOL section 5 B-signal, in common.b_signal): forecast = shipped_t + b (x_t - mean x), b = OLS slope of the shipped model's past
h-day errors on x over u + h <= t (>= 365 pairs), x clamped to its past 1st-99th percentile; h <= 365 only.
Not the paid version: providers that sell adjusted volume give other values, so NVT_PRICE (the first search's entry, untestable because free
proxies differ) stays on that list. This entry tests one free proxy. Batch 4."""
import numpy as np
import common as C

META = dict(id="NVT_SIGNAL", name="NVT Signal (log)", author="D. Kalichkin; W. Woo", source="https://docs.glassnode.com/guides-and-tutorials/metric-guides/nvt/nvt-signal",
            family="B", rule="B-signal", kin="NVT", ours=[], published="2026-12-23", needs=["PriceUSD", "BlkCnt", "CapMrktCurUSD", "TxVolUSD"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="family B: rule ours, shown only", source_verified=False)
WINDOW, SERIES = 90, "TxVolUSD"


def signal(D):
    days, v = C.full_daily(D, SERIES)                            # from its first value, availability lag applied, gaps carried forward
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.log10(D.series("CapMrktCurUSD") / C.on_days(D, days, C.sma(v, WINDOW)))
