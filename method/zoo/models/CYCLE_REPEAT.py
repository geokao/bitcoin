"""CYCLE_REPEAT — Bitbo Cycle Repeat.
Formula: repeats the price moves of the past 1,458 days over the next 1,458 days (Bitbo text); this harness
replays the last 210,000 blocks: forecast = y_t + (y_{s0+h} - y_{s0}), s0 = first day after height_t - 210,000 (core.f_bitbo).
Source: Bitbo https://charts.bitbo.io/cycle-repeat/
Undefined when h exceeds the replay length (about 1,400 days), so not at 1826 / 3652 d."""
import math
import numpy as np
import common as C
import core

META = dict(id="CYCLE_REPEAT", name="Bitbo Cycle Repeat (210,000-block replay)", author="Bitbo", source="https://charts.bitbo.io/cycle-repeat/",
            family="A", rule="A-wf", kin="CYCLE", ours=[180, 365], published="2026-12-21", needs=["PriceUSD", "BlkCnt"], pool_grid="daily",
            status="implemented", check=None, check_none_reason="Bitbo publishes the rule only; no fitted or dated figure found")


def fn(D, t, h):
    return core.f_bitbo(D.D, t)(h)
