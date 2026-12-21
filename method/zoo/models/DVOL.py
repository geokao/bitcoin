"""DVOL — Deribit implied-volatility band (family C).
Formula: range = price x exp(+- z DVOL/100 sqrt(h/365)), DVOL = annualized implied volatility in %.
Rule (PROTOCOL § 5 C): point = today; 80% band +- 1.2816 DVOL/100 sqrt(h/365) in ln (converted to log10 here); 1-90 d only;
data from 2021-03 -> scored on W22 only.
Source: https://www.deribit.com/api/v2/public/get_volatility_index_data (daily close of the BTC index)."""
import math
import numpy as np
import common as C

META = dict(id="DVOL", name="Deribit DVOL implied-volatility band", author="Deribit", source="https://www.deribit.com/statistics/BTC/volatility-index",
            family="C", rule="C", kin="VOL", ours=[], published="2026-12-21", needs=["DVOL"], pool_grid="daily", windows=["W22"],
            status="implemented", check=None, check_none_reason="not a reimplementation: the band is the vendor's own index under the protocol's rule")


def vol(D): return D.series("DVOL")
