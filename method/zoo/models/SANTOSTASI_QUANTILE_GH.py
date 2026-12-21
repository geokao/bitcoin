"""SANTOSTASI_QUANTILE_GH — Q50 quantile power law with decaying parallel bands (stephanlivera btc-pl).
Formula: Q50 quantile PL; parallel bands decay 1/(1 + 0.12 y), floor 0.30 (README).
Source: https://github.com/stephanlivera/btc-pl (README read only; no code run).
Implementation: the point is the Q50 calendar quantile regression on data <= origin (common.qr, tau 0.5); the repo's decaying
bands are a range rule, which the harness replaces by its one band rule (PROTOCOL § 5), so this point equals PLANC_T1's."""
import math
import numpy as np
import common as C
import core

META = dict(id="SANTOSTASI_QUANTILE_GH", name="Q50 quantile power law (btc-pl)", author="Santostasi (method); S. Livera (repo)",
            source="https://github.com/stephanlivera/btc-pl", family="A", rule="A-wf", kin="PL_QUANT", ours=[], published="2026-12-21",
            needs=["PriceUSD"], pool_grid="weekly", status="implemented", check=None,
            check_none_reason="README gives the method and a design constant, no fitted coefficient or dated value")


def fn(D, t, h):
    a, b = C.qr_fit(D.X[:t + 1], D.y[:t + 1], 0.5)
    return a + b * math.log10(D.dsg[t] + h)
