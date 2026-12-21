"""HALVING_GEOMEAN — halving-anchored geometric-mean cycle path (Ecoinometrics), walk-forward.
Formula (rebuilt from a secondary description, 2026-12-21; the source page was not opened, so the URL and wording are unverified: source_verified=False): P_proj(t) = P_halving x (prod_c P_c(t) / P_c(0))^(1/n), t = days since the halving, over the n past cycles c
(min/max envelope around it).
Source: Ecoinometrics, https://ecoinometrics.substack.com/p/bitcoins-growth-trajectory-after-the-halving
Implementation: halving k = first day whose block height reaches 210,000 k. At origin t in cycle k (s = days since halving k), the
point for t+h is log10 P(halving k) + mean over past cycles c >= 1 of [log10 P(halving c + s + h) - log10 P(halving c)], using only
cycles with halving c + s + h <= t and s + h no longer than that cycle (halving c to halving c+1): the source's path runs within one
cycle. Undefined when no past cycle qualifies (before 2016-07-09, and at 5-10 years). Point only; envelope not used. Batch 2."""
import math
import numpy as np
import common as C

META = dict(id="HALVING_GEOMEAN", name="Halving-anchored geometric-mean cycle path", author="Ecoinometrics",
            source="https://ecoinometrics.substack.com/p/bitcoins-growth-trajectory-after-the-halving", family="A", rule="A-wf", kin="CYCLE",
            ours=[], published="2026-12-21", needs=["PriceUSD", "BlkCnt"], pool_grid="daily", status="implemented", check=None,
            check_none_reason="no figure published by the source was available", source_verified=False)


def _halvings(D):
    if "halv" not in D.cache:
        D.cache["halv"] = [int(np.searchsorted(D.hgt, 210000.0 * k)) for k in range(1, int(D.hgt[-1] // 210000) + 1)]
    return D.cache["halv"]


def fn(D, t, h):
    k = int(D.hgt[t] // 210000)
    if k < 2: return None
    H = _halvings(D)[:k]                        # halving 1..k, all on or before t
    s = t - H[k - 1] + h
    d = [D.y[H[c] + s] - D.y[H[c]] for c in range(k - 1) if H[c] + s <= t and s <= H[c + 1] - H[c]]
    if not d: return None
    return float(D.y[H[k - 1]] + np.mean(d))
