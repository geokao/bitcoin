"""SANTOSTASI_PL — Santostasi power law, fixed coefficients.
Formula: price = 1e-17 * d^5.8, d = days since 2009-01-03.
Source: G. Santostasi via Decrypt (2024-02-02) https://decrypt.co/215484/bitcoin-power-law-predicts-1-million-btc-price-2033-heres-how-it-works
A-fixed: scored only on origins after 2024-02-02. Check = the walk-forward OLS exponent over his 2026 window (secondary source)."""
import math
import numpy as np
import common as C
import core

META = dict(id="SANTOSTASI_PL", name="Santostasi power law (fixed 1e-17 d^5.8)", author="G. Santostasi",
            source="https://decrypt.co/215484/bitcoin-power-law-predicts-1-million-btc-price-2033-heres-how-it-works", family="A",
            rule="A-fixed", kin="PL_CAL", ours=[], published="2024-02-02", needs=["PriceUSD"], pool_grid="daily", status="implemented",
            check=dict(fit_end="2026-02-18", value=5.69, tolerance=0.05, quantity="OLS exponent, window 2010-07-18..2026-02-18 (Santostasi & Perrenod 2026, quoted)",
                       source="https://arxiv.org/pdf/2605.21316", span="Santostasi and Perrenod (2026), who report \u02c6\u03b2 = 5.690 over a comparable window",
                       secondary=True))


def fn(D, t, h): return -17.0 + 5.8 * math.log10(D.dsg[t] + h)


def check_value(D, t): return D.D.fit(t)[1]
