"""RAINBOW_2014 — the original rainbow log regression (Trolololo, bitcointalk 2014), fixed.
Formula: y = 2.9065 ln(x) - 19.493 (log regression), x = days (origin not stated with the formula). y = log10 price and
x = days since 2009-01-09: with that origin the line reaches $1,000 on 2015-04-24 and $10,000 on 2017-11-22, exactly the dates
the author's 2014 post projects (checks.json), so that origin is used.
Source: https://www.blockchaincenter.net/en/bitcoin-rainbow-chart/ ; https://bitcointalk.org/index.php?topic=831547.0
A-fixed: published 2014-10-14 (chart v1.1, data until that day); scored only on later origins."""
import math
import numpy as np
import common as C
import core

META = dict(id="RAINBOW_2014", name="Original rainbow log regression (fixed)", author="Trolololo (bitcointalk)",
            source="https://bitcointalk.org/index.php?topic=831547.0", family="A", rule="A-fixed", kin="PL_CAL", ours=[], published="2014-10-14",
            needs=["PriceUSD"], pool_grid="daily", status="implemented",
            check=dict(fit_end="2014-10-14", value="2017-11-22", tolerance=180, quantity="date the line reaches $10,000 (days)",
                       source="https://bitcointalk.org/index.php?topic=831547.0",
                       span="Calculate today's trendline price HERE Projected: 1.000 24-04-2015 10.000 22-11-2017 100.000 16-07-2021 1.000.000 06-09-2026",
                       compare="date"))
X0 = C.dt.date(2009, 1, 9)
OFF = (X0 - core.GENESIS).days       # 6


def fn(D, t, h): return 2.9065 * math.log(D.dsg[t] + h - OFF) - 19.493


def check_value(D, t):
    x = math.exp((4 + 19.493) / 2.9065)
    return str(X0 + C.dt.timedelta(days=int(round(x))))
