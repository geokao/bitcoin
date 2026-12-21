"""R2 — Regime drift (family R, report-only).
Rule (PROTOCOL § 5 R): when MVRV < 1: point = today x median h-day return over past MVRV < 1 days with u + h <= t, band = its q10/q90; else the shipped model.
Both need a pool from >= 2 distinct bears (MVRV < 1 spells, spells < 120 days apart joined), else the shipped model.
Scored descriptively on MVRV < 1 origins; h <= 365. Source: PROTOCOL.md § 5 (this project's own rule)."""
import math
import numpy as np
import common as C

META = dict(id="R2", name="Regime drift", author="(protocol rule)", source="PROTOCOL.md § 5", family="R", rule="R", r_kind="R2",
            kin="REGIME", ours=[], published="2026-12-21", needs=["PriceUSD", "CapMVRVCur"], pool_grid="daily", status="implemented",
            check=None, check_none_reason="family R: report-only")
