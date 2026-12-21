"""R1 — Regime range (family R, report-only).
Rule (PROTOCOL § 5 R): RW point; RW_VOL band with the z pool restricted to past daily origins in the same MVRV regime (< 1 vs >= 1).
Both need a pool from >= 2 distinct bears (MVRV < 1 spells, spells < 120 days apart joined), else the shipped model.
Scored descriptively on MVRV < 1 origins; h <= 365. Source: PROTOCOL.md § 5 (this project's own rule)."""
import math
import numpy as np
import common as C

META = dict(id="R1", name="Regime range", author="(protocol rule)", source="PROTOCOL.md § 5", family="R", rule="R", r_kind="R1",
            kin="REGIME", ours=[], published="2026-12-21", needs=["PriceUSD", "CapMVRVCur"], pool_grid="daily", status="implemented",
            check=None, check_none_reason="family R: report-only")
