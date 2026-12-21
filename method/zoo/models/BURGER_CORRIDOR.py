"""BURGER_CORRIDOR — Burger power-law corridor, centre line (fixed, published 2019-09-04).
Formula: price = 10^(a + b*log10 d), a = -17.01593313, b = 5.84509376, d = days since 2009; support/cap offsets
not stated, so only the centre line is reproducible.
Source: H. C. Burger https://hcburger.com/blog/powerlaw/
A-fixed: scored only on origins after 2019-09-04."""
import math
import numpy as np
import common as C
import core

META = dict(id="BURGER_CORRIDOR", name="Burger power law centre (fixed)", author="H. C. Burger", source="https://hcburger.com/blog/powerlaw/",
            family="A", rule="A-fixed", kin="PL_CAL", ours=[], published="2019-09-04", needs=["PriceUSD"], pool_grid="daily", status="implemented",
            check=dict(fit_end="2019-09-03", value=5.84509376, tolerance=0.06, quantity="OLS slope of log10 P on log10 days, data to the post date",
                       source="https://hcburger.com/blog/powerlaw/", span="with a = -17.01593313 and the slope b = 5.84509376 with d the number of days since 2009"))


def fn(D, t, h): return -17.01593313 + 5.84509376 * math.log10(D.dsg[t] + h)


def check_value(D, t): return D.D.fit(t)[1]
