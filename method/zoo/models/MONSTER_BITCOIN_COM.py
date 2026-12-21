"""MONSTER_BITCOIN_COM — Bitcoin.com power-law curve (fixed).
Formula: price = 5.63373e-17*d^5.615, d = days since 2009-01-03 (constants as listed in the
monstermodels.live page code, read 2026-11-28; the page may have changed since).
Source: monstermodels.live (curve constants); publication date unknown.
A-fixed with `published` = the capture date (2026-11-28): the fit date is unknown, so only later origins are honest."""
import math
import numpy as np
import common as C
import core

META = dict(id="MONSTER_BITCOIN_COM", name="Bitcoin.com power-law curve (fixed)", author="(as listed on monstermodels.live)", source="https://monstermodels.live",
            family="A", rule="A-fixed", kin="PL_CAL", ours=[], published="2026-11-28", needs=["PriceUSD"], pool_grid="daily", status="implemented",
            check=None, check_none_reason="curve constants from a third-party page; no author-published dated output or fit date")
LOG_A = math.log10(1.0 * 5.63373e-17)


def fn(D, t, h): return LOG_A + 5.615 * math.log10(D.dsg[t] + h)
