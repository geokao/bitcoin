"""DACOINMINSTER — 2013 frozen power law (zero parameters after its fit).
Formula: Price = 4.41877086088824e-17 * days_since_genesis^5.59806919936792 (fit Feb 2013, never refit).
Source: https://bitcointalk.org/index.php?topic=143833.0
A-fixed: scored only on origins after 2013-02-13."""
import math
import numpy as np
import common as C
import core

META = dict(id="DACOINMINSTER", name="Dacoinminster 2013 power law (fixed)", author="dacoinminster (bitcointalk)",
            source="https://bitcointalk.org/index.php?topic=143833.0", family="A", rule="A-fixed", kin="PL_CAL", ours=[],
            published="2013-02-13", needs=["PriceUSD"], pool_grid="daily", status="implemented",
            check=dict(fit_end="2013-02-13", value=5.59806919936792, tolerance=0.05, quantity="OLS exponent of a fit ending 2013-02-13 (his Excel power trendline)",
                       source="https://bitcointalk.org/index.php?topic=143833.0",
                       span="The power function was suggested by Excel, and is \"= 4.41877086088824E-17*(X^5.59806919936792)\" where X is days since the Genesis Block"))

LOG_A = math.log10(4.41877086088824e-17)


def fn(D, t, h): return LOG_A + 5.59806919936792 * math.log10(D.dsg[t] + h)


def check_value(D, t): return D.D.fit(t)[1]
