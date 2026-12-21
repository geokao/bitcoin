"""PLANC_PERCENTILE — PlanC Bitcoin Percentile Model, median line with the published fixed constants.
Formula: quantile power law; "today $90,053 / 5 yrs $299K / 10 yrs $808K" (PlanC, 2026-12-02); components T1/T3/T4/lows.
The only fixed constants on record (monstermodels.live page code, read 2026-11-28; the page may have changed since):
log10 P = -29.445 + 5.722 log10(height) + 0.5301 * (1 - tanh(0.1968 * height / 1e5 / 2)^(5/4))   (median line, q4).
Source: https://x.com/TheRealPlanC/status/2128251788277023085
A-fixed: publication date of these constants unknown, so `published` = their capture date (2026-11-28); future height = h0 + 144 d."""
import math
import numpy as np
import common as C
import core

META = dict(id="PLANC_PERCENTILE", name="PlanC Percentile Model (median line, fixed constants)", author="PlanC",
            source="https://x.com/TheRealPlanC/status/2128251788277023085", family="A", rule="A-fixed", kin="PL_DECAY", ours=[],
            published="2026-11-28", needs=["BlkCnt"], pool_grid="daily", status="implemented",
            check=dict(fit_end="2026-12-02", value=90053.0, tolerance=0.06, quantity="median-line value in USD on the stated day (log10 tolerance)",
                       source="https://x.com/TheRealPlanC/status/2128251788277023085",
                       span="Bitcoin Percentile Model Today: $90,053 5 yrs: $299K 10 yrs: $808K", compare="log10"))


def line(hgt): return -29.445 + 5.722 * math.log10(hgt) + 0.5301 * (1 - math.tanh(0.1968 * hgt / 1e5 / 2) ** (5 / 4))


def fn(D, t, h): return line(C.fut_height(D, t, h, "144"))


def check_value(D, t): return 10 ** line(D.hgt[t])
