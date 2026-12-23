# Model zoo — generated results (do not edit; run.py writes this file)

Phase scoring · harness `8ce6b6d1e3fd` · data `d5ee3315ea51` · data end 2026-12-19 · made 2026-12-23T10:58:50Z

## Controls

| control | result |
|---|---|
| shipped 1 d RW_VOL | score 0.0587065810 vs stored 0.0587065810, diff 0, n 545 |
| shipped 7 d PULL_VOL | score 0.1479997424 vs stored 0.1479997424, diff 0, n 544 |
| shipped 30 d RW_VOL | score 0.3826922559 vs stored 0.3826922559, diff 0, n 541 |
| shipped 90 d RW_VOL | score 0.7717237284 vs stored 0.7717237284, diff 0, n 533 |
| shipped 180 d B_ENS | score 0.1184954305 vs stored 0.1184954305, diff 0, n 520 |
| shipped 365 d B_ENS | score 0.1328760633 vs stored 0.1328760633, diff 0, n 493 |
| shipped 1826 d B_LINE | score 0.1457840862 vs stored 0.1457840862, diff 0, n 285 |
| shipped 3652 d B_LINE | score 0.1725660144 vs stored 0.1725660144, diff 0, n 207 |
| bootstrap 7d RW_VOL-PULL_VOL | CI [0.001566, 0.007493] vs stored [0.001566, 0.007493] |
| bootstrap 180d B_ENS-C_ENS | CI [-0.018430, 0.000802] vs stored [-0.018430, 0.000802] |
| look-ahead (6 dates, every model) | max diff 0 over 3264 comparisons |
| cache isolation (fresh data, reverse order) | max diff 0 over 2793 points; planted shared key flagged: True |
| checks.json vs model files | 15 figures, 0 mismatched; perturbed copy flagged: True |
| leak: B-anchor m_t on the full sample (REALIZED_PRICE) | max diff 0.0763 — detected |
| leak: band z pool including u + h > t (RW_VOL) | max diff 0.0349 — detected |
| leak: B-signal OLS on all pairs (MVRV) | max diff inf — detected |
| leak: series read without its avail lag (M2, FRED month+2) | max diff 0.244 — detected |
| leak: extra: A-wf refit on the full sample (C_LINE form) | max diff 0.166 — detected |
| leak: extra: memoised quantile fit reads day t+1 (PLANC_T1 form) | max diff 0.000934 — detected |
| leak: extra: a model's own range reads day t+1 (GARCH_11_T, Amendment A3) | max diff 0.0652 — detected |
| R pools max(u)+h <= t | 4823 pools, max excess 0, pass |

## Planted gate controls (ORACLE must be lower with p < 0.05 at decidable lengths; COPY must be tied)

| h | shipped score | ORACLE bin | ORACLE status | COPY bin | COPY diff | reality-check p |
|---|---|---|---|---|---|---|
| 1 | 0.0587 | lower | decidable | tied | 0.000000 | 0.0000 |
| 7 | 0.1480 | lower | decidable | tied | 0.000000 | 0.0000 |
| 30 | 0.3827 | lower | decidable | tied | 0.000000 | 0.0000 |
| 90 | 0.7717 | lower | decidable | tied | 0.000000 | 0.0000 |
| 180 | 0.1185 | lower | decidable | tied | 0.000000 | 0.0000 |
| 365 | 0.1329 | lower | decidable | tied | 0.000000 | 0.0005 |
| 1826 | 0.1458 | lower | shown (not decidable: n < 52 or < 8 effective blocks) | tied | 0.000000 | - |
| 3652 | 0.1726 | lower | shown (not decidable: n < 52 or < 8 effective blocks) | tied | 0.000000 | - |

## 1 d — shipped RW_VOL (W16, 545 origins, score 0.0587) · counted 7 models / 5 kin · reality-check p 0.7780

| id | rev | kin | fam | n | start | eff blocks | score | shipped | diff | 90% CI | bin | miss x | bias x | coverage | counted / shown because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SHIPPED_RW_VOL | -/- | - | control | 545 | - | - | 0.0587 | - | - | - | - | - | - | - | control row |
| C_LINE | 2/2 | PL_CAL | A | 545 | 2016-07-10 | 41.92 | 0.9897 | 0.0587 | 0.9310 | [0.7951, 1.0795] | clearly worse | 1.530 | 1.210 | 0.846 | counted |
| B_LINE | 2/2 | PL_BLOCK | A | 545 | 2016-07-10 | 41.92 | 0.9633 | 0.0587 | 0.9046 | [0.7565, 1.0653] | clearly worse | 1.476 | 1.054 | 0.829 | unverified reimplementation (no check) |
| CYCLE_REPEAT | 3/3 | CYCLE | A | 545 | 2016-07-10 | 41.92 | 0.0982 | 0.0587 | 0.0395 | [0.0320, 0.0466] | clearly worse | 1.031 | 1.002 | 0.806 | unverified reimplementation (no check) |
| PLANC_T1 | 2/2 | PL_QUANT | A | 545 | 2016-07-10 | 41.92 | 0.9243 | 0.0587 | 0.8656 | [0.7240, 1.0275] | clearly worse | 1.415 | 1.028 | 0.815 | unverified reimplementation (no check) |
| PLANC_T3 | 2/2 | PL_QUANT | A | 545 | 2016-07-10 | 41.92 | 0.8788 | 0.0587 | 0.8201 | [0.6768, 0.9863] | clearly worse | 1.429 | 0.942 | 0.806 | unverified reimplementation (no check) |
| PLANC_T4 | 2/2 | PL_DECAY | A | 545 | 2016-07-10 | 41.92 | 0.8021 | 0.0587 | 0.7434 | [0.6416, 0.8477] | clearly worse | 1.412 | 0.884 | 0.813 | unverified reimplementation (no check) |
| PLANC_PERCENTILE | 2/2 | PL_DECAY | A | 3 | 2026-11-29 | 0.23 | 0.9637 | 0.0397 | 0.9239 | [0.5064, 0.9239] | clearly worse | 2.085 | 2.085 | 1.000 | not decidable |
| SANTOSTASI_QUANTILE_GH | 2/2 | PL_QUANT | A | 545 | 2016-07-10 | 41.92 | 0.9243 | 0.0587 | 0.8656 | [0.7240, 1.0275] | clearly worse | 1.415 | 1.028 | 0.815 | unverified reimplementation (no check) |
| SANTOSTASI_PL | 2/2 | PL_CAL | A | 150 | 2024-02-04 | 11.54 | 0.6119 | 0.0448 | 0.5670 | [0.4436, 0.6677] | clearly worse | 1.304 | 0.964 | 0.840 | A-fixed (shown, never counted) |
| DACOINMINSTER | 2/2 | PL_CAL | A | 545 | 2016-07-10 | 41.92 | 0.8044 | 0.0587 | 0.7457 | [0.6569, 0.8326] | clearly worse | 1.448 | 0.751 | 0.850 | A-fixed (shown, never counted) |
| BURGER_CORRIDOR | 2/2 | PL_CAL | A | 380 | 2019-09-08 | 29.23 | 0.8592 | 0.0571 | 0.8021 | [0.7045, 0.8885] | clearly worse | 1.583 | 1.396 | 0.821 | A-fixed (shown, never counted) |
| LPPL_PERRENOD_M1A | 2/2 | LPPL | A | 545 | 2016-07-10 | 41.92 | 1.1343 | 0.0587 | 1.0756 | [0.7923, 1.3849] | clearly worse | 1.412 | 1.005 | 0.611 | counted |
| LPPL_PERRENOD_M1C | 2/2 | LPPL | A | 545 | 2016-07-10 | 41.92 | 0.9146 | 0.0587 | 0.8559 | [0.6416, 1.1146] | clearly worse | 1.448 | 1.074 | 0.642 | counted |
| BAQUERO_ORIGIN_SHIFT | 2/2 | PL_SHIFT | A | 545 | 2016-07-10 | 41.92 | 1.0282 | 0.0587 | 0.9695 | [0.8335, 1.1211] | clearly worse | 1.609 | 1.378 | 0.844 | counted |
| LOGGROWTH_GENERIC | 2/2 | SIGMOID | A | 545 | 2016-07-10 | 41.92 | 0.8335 | 0.0587 | 0.7748 | [0.6714, 0.8880] | clearly worse | 1.479 | 0.722 | 0.861 | unverified reimplementation (check failed) |
| S2F_PLANB | 2/2 | S2F | A | 545 | 2016-07-10 | 41.92 | 1.0952 | 0.0587 | 1.0365 | [0.8871, 1.2005] | clearly worse | 2.240 | 2.224 | 0.752 | unverified reimplementation (check failed) |
| S2F_PLANB_FIXED | 2/2 | S2F | A | 404 | 2019-03-24 | 31.08 | 2.1127 | 0.0574 | 2.0552 | [1.5049, 2.6023] | clearly worse | 2.288 | 2.288 | 0.488 | A-fixed (shown, never counted) |
| S2I | 4/4 | S2F | A | 545 | 2016-07-10 | 41.92 | 1.2398 | 0.0587 | 1.1811 | [0.9907, 1.3901] | clearly worse | 2.221 | 2.200 | 0.701 | unverified reimplementation (no check) |
| RAINBOW_2014 | 2/2 | PL_CAL | A | 545 | 2016-07-10 | 41.92 | 1.8252 | 0.0587 | 1.7665 | [1.5957, 1.9382] | clearly worse | 5.670 | 5.670 | 0.767 | A-fixed (shown, never counted) |
| METCALFE_ADDR | 2/2 | NETWORK | A | 545 | 2016-07-10 | 41.92 | 3.0109 | 0.0587 | 2.9522 | [2.5196, 3.4671] | clearly worse | 5.367 | 0.186 | 0.334 | unverified reimplementation (no check) |
| MONSTER_BITCOIN_COM | 2/2 | PL_CAL | A | 3 | 2026-11-29 | 0.23 | 1.1848 | 0.0397 | 1.1451 | [1.1273, 1.1690] | clearly worse | 3.159 | 3.159 | 0.667 | not decidable |
| MONSTER_FAIRPRICE | 2/2 | PL_CAL | A | 3 | 2026-11-29 | 0.23 | 1.7846 | 0.0397 | 1.7449 | [1.6677, 1.8650] | clearly worse | 2.440 | 2.440 | 0.000 | not decidable |
| MULTI_SIGMOID | 2/2 | SIGMOID | A | 545 | 2016-07-10 | 41.92 | 0.8913 | 0.0587 | 0.8326 | [0.6535, 1.0445] | clearly worse | 1.525 | 0.788 | 0.622 | counted |
| HALVING_ANALOG | 2/2 | CYCLE | A | - | - | - | - | - | - | - | - | - | - | - | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| REALIZED_PRICE | 3/3 | REALIZED | B | 545 | 2016-07-10 | 41.92 | 0.3676 | 0.0587 | 0.3089 | [0.2693, 0.3509] | clearly worse | 1.708 | 0.585 | 0.844 | family B (rule ours) |
| MA200W | 3/3 | MA_LONG | B | 545 | 2016-07-10 | 41.92 | 0.3950 | 0.0587 | 0.3363 | [0.3022, 0.3695] | clearly worse | 1.905 | 0.525 | 0.839 | family B (rule ours) |
| MA4Y | 3/3 | MA_LONG | B | 545 | 2016-07-10 | 41.92 | 0.3920 | 0.0587 | 0.3333 | [0.3010, 0.3682] | clearly worse | 1.945 | 0.514 | 0.804 | family B (rule ours) |
| MAYER | 2/2 | MA_SHORT | B | 545 | 2016-07-10 | 41.92 | 0.1258 | 0.0587 | 0.0671 | [0.0538, 0.0799] | clearly worse | 1.161 | 0.861 | 0.861 | family B (rule ours) |
| GOLDEN_RATIO | 3/3 | MA_SHORT | B | 545 | 2016-07-10 | 41.92 | 0.1997 | 0.0587 | 0.1410 | [0.1208, 0.1590] | clearly worse | 1.316 | 0.760 | 0.925 | family B (rule ours) |
| THERMOCAP | 3/3 | MINER_COST | B | 545 | 2016-07-10 | 41.92 | 1.4383 | 0.0587 | 1.3796 | [1.2550, 1.5095] | clearly worse | 9.017 | 0.111 | 0.767 | family B (rule ours) |
| DELTA_CAP | 2/2 | REALIZED | B | 545 | 2016-07-10 | 41.92 | 0.7390 | 0.0587 | 0.6802 | [0.6018, 0.7647] | clearly worse | 2.907 | 0.344 | 0.870 | family B (rule ours) |
| TOP_CAP | 2/2 | REALIZED | B | 545 | 2016-07-10 | 41.92 | 1.5903 | 0.0587 | 1.5316 | [1.3695, 1.7044] | clearly worse | 8.958 | 8.958 | 0.912 | family B (rule ours) |
| MVRV | 2/2 | MVRV | B | 545 | 2016-07-10 | 41.92 | 0.0588 | 0.0587 | 0.0001 | [-0.0003, 0.0005] | tied | 1.017 | 0.999 | 0.739 | family B (rule ours) |
| MVRV_Z | 3/3 | MVRV | B | 545 | 2016-07-10 | 41.92 | 0.0591 | 0.0587 | 0.0004 | [-0.0001, 0.0009] | tied | 1.018 | 0.999 | 0.738 | family B (rule ours) |
| PUELL | 3/3 | MINER_COST | B | 545 | 2016-07-10 | 41.92 | 0.0586 | 0.0587 | -0.0001 | [-0.0002, 0.0000] | lower | 1.018 | 0.999 | 0.736 | family B (rule ours) |
| HASH_RIBBONS | 3/3 | HASHRATE | B | 545 | 2016-07-10 | 41.92 | 0.0586 | 0.0587 | -0.0001 | [-0.0003, 0.0001] | lower | 1.018 | 0.998 | 0.736 | family B (rule ours) |
| FEAR_GREED | 2/2 | SENTIMENT | B | 382 | 2019-08-25 | 29.38 | 0.0569 | 0.0572 | -0.0003 | [-0.0008, 0.0002] | lower | 1.016 | 0.999 | 0.715 | family B (rule ours) |
| M2 | 2/2 | LIQUIDITY | B | 545 | 2016-07-10 | 41.92 | 0.0589 | 0.0587 | 0.0002 | [-0.0001, 0.0005] | tied | 1.018 | 0.999 | 0.732 | family B (rule ours) |
| RSI_14 | 2/2 | TECHNICAL | B | 545 | 2016-07-10 | 41.92 | 0.0588 | 0.0587 | 0.0001 | [-0.0008, 0.0009] | tied | 1.019 | 0.998 | 0.730 | family B (rule ours) |
| DVOL | 2/2 | VOL | C | 259 | 2022-01-02 | 19.92 | 0.0494 | 0.0518 | -0.0024 | [-0.0049, 0.0000] | lower | 1.015 | 0.999 | 0.815 | counted |
| R1 | 1/1 | REGIME | R | 47 | 2018-11-25 | 3.62 | 0.0456 | 0.0457 | -0.0002 | [-0.0017, 0.0019] | lower | 1.018 | 1.006 | 0.745 | not decidable |
| R2 | 1/1 | REGIME | R | 47 | 2018-11-25 | 3.62 | 0.0533 | 0.0457 | 0.0075 | [0.0032, 0.0144] | clearly worse | 1.018 | 1.007 | 0.809 | not decidable |
| S2F_463D | 2/2 | S2F | A | 545 | 2016-07-10 | 41.92 | 1.1169 | 0.0587 | 1.0582 | [0.9019, 1.2312] | clearly worse | 2.140 | 2.140 | 0.739 | unverified reimplementation (no check) |
| S2FX | 2/2 | S2F | A | 346 | 2020-05-03 | 26.62 | 4.8827 | 0.0578 | 4.8250 | [3.9742, 5.7050] | clearly worse | 12.046 | 12.046 | 0.142 | A-fixed (shown, never counted) |
| HALVING_GEOMEAN | 2/2 | CYCLE | A | 499 | 2017-01-29 | 38.38 | 1.4799 | 0.0609 | 1.4190 | [1.2257, 1.6132] | clearly worse | 3.985 | 3.985 | 0.711 | unverified reimplementation (no check) |
| MVRV_EXTREME_BANDS | 3/3 | REALIZED | B | 545 | 2016-07-10 | 41.92 | 0.4591 | 0.0587 | 0.4004 | [0.3399, 0.4624] | clearly worse | 1.547 | 1.547 | 0.894 | family B (rule ours) |
| AVG_PRICE | 2/2 | REALIZED | B | 545 | 2016-07-10 | 41.92 | 0.9067 | 0.0587 | 0.8480 | [0.7711, 0.9318] | clearly worse | 3.907 | 0.256 | 0.754 | family B (rule ours) |
| INVESTOR_PRICE | 2/2 | REALIZED | B | 545 | 2016-07-10 | 41.92 | 0.5960 | 0.0587 | 0.5373 | [0.4612, 0.6191] | clearly worse | 2.188 | 0.457 | 0.868 | family B (rule ours) |
| MA2Y_MULT | 2/2 | MA_LONG | B | 545 | 2016-07-10 | 41.92 | 0.4913 | 0.0587 | 0.4326 | [0.3588, 0.5051] | clearly worse | 1.694 | 0.590 | 0.851 | family B (rule ours) |
| AHR999 | 2/2 | AHR999 | B | 545 | 2016-07-10 | 41.92 | 0.0587 | 0.0587 | -0.0000 | [-0.0000, 0.0000] | lower | 1.017 | 0.999 | 0.732 | family B (rule ours) |
| PI_CYCLE | 3/3 | MA_CROSS | B | 545 | 2016-07-10 | 41.92 | 0.0586 | 0.0587 | -0.0001 | [-0.0003, 0.0000] | lower | 1.017 | 0.999 | 0.738 | family B (rule ours) |
| PI_CYCLE_BOTTOM | 2/2 | MA_CROSS | B | 545 | 2016-07-10 | 41.92 | 0.0586 | 0.0587 | -0.0001 | [-0.0004, 0.0000] | lower | 1.018 | 0.999 | 0.738 | family B (rule ours) |
| BPT_BANDS | 2/2 | MA_LONG | B | 545 | 2016-07-10 | 41.92 | 0.0586 | 0.0587 | -0.0001 | [-0.0004, 0.0002] | lower | 1.018 | 0.998 | 0.739 | family B (rule ours) |
| EUTHYMIA | 1/1 | PL_CAL | A | 545 | 2016-07-10 | 41.92 | 0.0586 | 0.0587 | -0.0001 | [-0.0004, 0.0001] | lower | 1.017 | 1.000 | 0.738 | counted |
| MACD_12_26_9 | 1/1 | TECHNICAL | B | 545 | 2016-07-10 | 41.92 | 0.0587 | 0.0587 | -0.0000 | [-0.0001, 0.0001] | lower | 1.017 | 0.999 | 0.734 | family B (rule ours) |
| BOLLINGER_PB | 1/1 | TECHNICAL | B | 545 | 2016-07-10 | 41.92 | 0.0584 | 0.0587 | -0.0003 | [-0.0009, 0.0004] | lower | 1.018 | 0.998 | 0.736 | family B (rule ours) |
| MA_50_200 | 1/1 | TECHNICAL | B | 545 | 2016-07-10 | 41.92 | 0.0587 | 0.0587 | 0.0000 | [-0.0001, 0.0001] | tied | 1.017 | 0.999 | 0.728 | family B (rule ours) |
| GARCH_11_T | 1/1 | GARCH | A | 545 | 2016-07-10 | 41.92 | 0.0606 | 0.0587 | 0.0019 | [0.0010, 0.0031] | clearly worse | 1.017 | 1.001 | 0.686 | unverified reimplementation (check failed) |
| TSMOM | 1/1 | MOMENTUM | A | 545 | 2016-07-10 | 41.92 | 0.0585 | 0.0587 | -0.0002 | [-0.0004, 0.0001] | lower | 1.017 | 1.001 | 0.732 | unverified reimplementation (no check) |
| NVT_SIGNAL | 1/1 | NVT | B | 545 | 2016-07-10 | 41.92 | 0.0588 | 0.0587 | 0.0001 | [-0.0000, 0.0003] | tied | 1.017 | 1.000 | 0.730 | family B (rule ours) |

## 7 d — shipped PULL_VOL (W16, 544 origins, score 0.1480) · counted 6 models / 5 kin · reality-check p 0.8270

| id | rev | kin | fam | n | start | eff blocks | score | shipped | diff | 90% CI | bin | miss x | bias x | coverage | counted / shown because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SHIPPED_PULL_VOL | -/- | - | control | 544 | - | - | 0.1480 | - | - | - | - | - | - | - | control row |
| C_LINE | 2/2 | PL_CAL | A | 544 | 2016-07-10 | 41.85 | 0.9909 | 0.1480 | 0.8429 | [0.7128, 0.9864] | clearly worse | 1.524 | 1.206 | 0.842 | ours at this length |
| B_LINE | 2/2 | PL_BLOCK | A | 544 | 2016-07-10 | 41.85 | 0.9624 | 0.1480 | 0.8144 | [0.6730, 0.9697] | clearly worse | 1.470 | 1.049 | 0.838 | unverified reimplementation (no check) |
| CYCLE_REPEAT | 3/3 | CYCLE | A | 544 | 2016-07-10 | 41.85 | 0.3207 | 0.1480 | 0.1727 | [0.1501, 0.1978] | clearly worse | 1.088 | 1.004 | 0.868 | unverified reimplementation (no check) |
| PLANC_T1 | 2/2 | PL_QUANT | A | 544 | 2016-07-10 | 41.85 | 0.9370 | 0.1480 | 0.7890 | [0.6507, 0.9499] | clearly worse | 1.409 | 1.029 | 0.811 | unverified reimplementation (no check) |
| PLANC_T3 | 2/2 | PL_QUANT | A | 544 | 2016-07-10 | 41.85 | 0.8899 | 0.1480 | 0.7419 | [0.6062, 0.8972] | clearly worse | 1.417 | 0.931 | 0.807 | unverified reimplementation (no check) |
| PLANC_T4 | 2/2 | PL_DECAY | A | 544 | 2016-07-10 | 41.85 | 0.8053 | 0.1480 | 0.6573 | [0.5614, 0.7549] | clearly worse | 1.402 | 0.884 | 0.809 | unverified reimplementation (no check) |
| PLANC_PERCENTILE | 2/2 | PL_DECAY | A | 2 | 2026-11-29 | 0.15 | 1.0845 | 0.5304 | 0.5541 | [0.0322, 0.5541] | clearly worse | 2.120 | 2.120 | 0.500 | not decidable |
| SANTOSTASI_QUANTILE_GH | 2/2 | PL_QUANT | A | 544 | 2016-07-10 | 41.85 | 0.9370 | 0.1480 | 0.7890 | [0.6507, 0.9499] | clearly worse | 1.409 | 1.029 | 0.811 | unverified reimplementation (no check) |
| SANTOSTASI_PL | 2/2 | PL_CAL | A | 149 | 2024-02-04 | 11.46 | 0.6248 | 0.1094 | 0.5154 | [0.3892, 0.6050] | clearly worse | 1.300 | 0.962 | 0.832 | A-fixed (shown, never counted) |
| DACOINMINSTER | 2/2 | PL_CAL | A | 544 | 2016-07-10 | 41.85 | 0.8005 | 0.1480 | 0.6525 | [0.5683, 0.7342] | clearly worse | 1.455 | 0.751 | 0.857 | A-fixed (shown, never counted) |
| BURGER_CORRIDOR | 2/2 | PL_CAL | A | 379 | 2019-09-08 | 29.15 | 0.8637 | 0.1339 | 0.7298 | [0.6377, 0.8049] | clearly worse | 1.582 | 1.410 | 0.826 | A-fixed (shown, never counted) |
| LPPL_PERRENOD_M1A | 2/2 | LPPL | A | 544 | 2016-07-10 | 41.85 | 1.1337 | 0.1480 | 0.9857 | [0.7056, 1.2870] | clearly worse | 1.420 | 1.001 | 0.631 | counted |
| LPPL_PERRENOD_M1C | 2/2 | LPPL | A | 544 | 2016-07-10 | 41.85 | 0.9150 | 0.1480 | 0.7670 | [0.5625, 1.0143] | clearly worse | 1.470 | 1.074 | 0.651 | counted |
| BAQUERO_ORIGIN_SHIFT | 2/2 | PL_SHIFT | A | 544 | 2016-07-10 | 41.85 | 1.0327 | 0.1480 | 0.8847 | [0.7533, 1.0307] | clearly worse | 1.629 | 1.380 | 0.836 | counted |
| LOGGROWTH_GENERIC | 2/2 | SIGMOID | A | 544 | 2016-07-10 | 41.85 | 0.8434 | 0.1480 | 0.6954 | [0.5989, 0.7977] | clearly worse | 1.471 | 0.725 | 0.866 | unverified reimplementation (check failed) |
| S2F_PLANB | 2/2 | S2F | A | 544 | 2016-07-10 | 41.85 | 1.1030 | 0.1480 | 0.9550 | [0.8033, 1.1178] | clearly worse | 2.246 | 2.232 | 0.746 | unverified reimplementation (check failed) |
| S2F_PLANB_FIXED | 2/2 | S2F | A | 403 | 2019-03-24 | 31.0 | 2.1447 | 0.1369 | 2.0078 | [1.4432, 2.5489] | clearly worse | 2.214 | 2.214 | 0.474 | A-fixed (shown, never counted) |
| S2I | 4/4 | S2F | A | 544 | 2016-07-10 | 41.85 | 1.2484 | 0.1480 | 1.1004 | [0.9072, 1.3067] | clearly worse | 2.220 | 2.187 | 0.697 | unverified reimplementation (no check) |
| RAINBOW_2014 | 2/2 | PL_CAL | A | 544 | 2016-07-10 | 41.85 | 1.8379 | 0.1480 | 1.6899 | [1.5175, 1.8560] | clearly worse | 5.714 | 5.714 | 0.759 | A-fixed (shown, never counted) |
| METCALFE_ADDR | 2/2 | NETWORK | A | 544 | 2016-07-10 | 41.85 | 2.9976 | 0.1480 | 2.8496 | [2.4121, 3.3686] | clearly worse | 5.437 | 0.184 | 0.340 | unverified reimplementation (no check) |
| MONSTER_BITCOIN_COM | 2/2 | PL_CAL | A | 2 | 2026-11-29 | 0.15 | 1.7425 | 0.5304 | 1.2121 | [1.2121, 1.3128] | clearly worse | 3.212 | 3.212 | 0.500 | not decidable |
| MONSTER_FAIRPRICE | 2/2 | PL_CAL | A | 2 | 2026-11-29 | 0.15 | 2.2719 | 0.5304 | 1.7415 | [1.7415, 2.1025] | clearly worse | 2.481 | 2.481 | 0.000 | not decidable |
| MULTI_SIGMOID | 2/2 | SIGMOID | A | 544 | 2016-07-10 | 41.85 | 0.8929 | 0.1480 | 0.7449 | [0.5812, 0.9456] | clearly worse | 1.532 | 0.787 | 0.658 | counted |
| HALVING_ANALOG | 2/2 | CYCLE | A | - | - | - | - | - | - | - | - | - | - | - | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| REALIZED_PRICE | 3/3 | REALIZED | B | 544 | 2016-07-10 | 41.85 | 0.3977 | 0.1480 | 0.2497 | [0.2176, 0.2896] | clearly worse | 1.699 | 0.589 | 0.831 | family B (rule ours) |
| MA200W | 3/3 | MA_LONG | B | 544 | 2016-07-10 | 41.85 | 0.4205 | 0.1480 | 0.2725 | [0.2474, 0.3029] | clearly worse | 1.893 | 0.528 | 0.842 | family B (rule ours) |
| MA4Y | 3/3 | MA_LONG | B | 544 | 2016-07-10 | 41.85 | 0.4176 | 0.1480 | 0.2696 | [0.2460, 0.3014] | clearly worse | 1.933 | 0.517 | 0.816 | family B (rule ours) |
| MAYER | 2/2 | MA_SHORT | B | 544 | 2016-07-10 | 41.85 | 0.1989 | 0.1480 | 0.0509 | [0.0388, 0.0668] | clearly worse | 1.157 | 0.865 | 0.829 | family B (rule ours) |
| GOLDEN_RATIO | 3/3 | MA_SHORT | B | 544 | 2016-07-10 | 41.85 | 0.2410 | 0.1480 | 0.0930 | [0.0800, 0.1075] | clearly worse | 1.305 | 0.766 | 0.906 | family B (rule ours) |
| THERMOCAP | 3/3 | MINER_COST | B | 544 | 2016-07-10 | 41.85 | 1.4537 | 0.1480 | 1.3057 | [1.1895, 1.4366] | clearly worse | 8.821 | 0.113 | 0.768 | family B (rule ours) |
| DELTA_CAP | 2/2 | REALIZED | B | 544 | 2016-07-10 | 41.85 | 0.7596 | 0.1480 | 0.6116 | [0.5441, 0.6888] | clearly worse | 2.894 | 0.346 | 0.875 | family B (rule ours) |
| TOP_CAP | 2/2 | REALIZED | B | 544 | 2016-07-10 | 41.85 | 1.5867 | 0.1480 | 1.4387 | [1.2835, 1.6051] | clearly worse | 8.985 | 8.985 | 0.906 | family B (rule ours) |
| MVRV | 2/2 | MVRV | B | 544 | 2016-07-10 | 41.85 | 0.1527 | 0.1480 | 0.0047 | [0.0008, 0.0093] | clearly worse | 1.052 | 1.008 | 0.805 | family B (rule ours) |
| MVRV_Z | 3/3 | MVRV | B | 544 | 2016-07-10 | 41.85 | 0.1531 | 0.1480 | 0.0051 | [0.0009, 0.0107] | clearly worse | 1.050 | 1.004 | 0.803 | family B (rule ours) |
| PUELL | 3/3 | MINER_COST | B | 544 | 2016-07-10 | 41.85 | 0.1479 | 0.1480 | -0.0001 | [-0.0014, 0.0017] | lower | 1.045 | 1.004 | 0.822 | family B (rule ours) |
| HASH_RIBBONS | 3/3 | HASHRATE | B | 544 | 2016-07-10 | 41.85 | 0.1493 | 0.1480 | 0.0013 | [-0.0003, 0.0030] | tied | 1.046 | 0.995 | 0.820 | family B (rule ours) |
| FEAR_GREED | 2/2 | SENTIMENT | B | 380 | 2019-09-01 | 29.23 | 0.1337 | 0.1338 | -0.0001 | [-0.0032, 0.0035] | lower | 1.042 | 1.011 | 0.805 | family B (rule ours) |
| M2 | 2/2 | LIQUIDITY | B | 544 | 2016-07-10 | 41.85 | 0.1545 | 0.1480 | 0.0065 | [0.0029, 0.0116] | clearly worse | 1.051 | 1.011 | 0.814 | family B (rule ours) |
| RSI_14 | 2/2 | TECHNICAL | B | 544 | 2016-07-10 | 41.85 | 0.1523 | 0.1480 | 0.0043 | [0.0005, 0.0089] | clearly worse | 1.054 | 1.001 | 0.824 | family B (rule ours) |
| DVOL | 2/2 | VOL | C | 258 | 2022-01-02 | 19.85 | 0.1156 | 0.1171 | -0.0015 | [-0.0046, 0.0030] | lower | 1.036 | 1.001 | 0.872 | counted |
| R1 | 1/1 | REGIME | R | 46 | 2018-11-25 | 3.54 | 0.1529 | 0.1614 | -0.0085 | [-0.0162, -0.0002] | lower | 1.031 | 0.987 | 0.870 | not decidable |
| R2 | 1/1 | REGIME | R | 46 | 2018-11-25 | 3.54 | 0.1488 | 0.1614 | -0.0126 | [-0.0369, 0.0010] | lower | 1.022 | 1.001 | 0.870 | not decidable |
| S2F_463D | 2/2 | S2F | A | 544 | 2016-07-10 | 41.85 | 1.1279 | 0.1480 | 0.9799 | [0.8220, 1.1500] | clearly worse | 2.162 | 2.162 | 0.748 | unverified reimplementation (no check) |
| S2FX | 2/2 | S2F | A | 345 | 2020-05-03 | 26.54 | 4.9345 | 0.1262 | 4.8082 | [3.9434, 5.6870] | clearly worse | 11.941 | 11.941 | 0.139 | A-fixed (shown, never counted) |
| HALVING_GEOMEAN | 2/2 | CYCLE | A | 495 | 2017-02-05 | 38.08 | 1.5085 | 0.1475 | 1.3610 | [1.1677, 1.5654] | clearly worse | 3.945 | 3.945 | 0.709 | unverified reimplementation (no check) |
| MVRV_EXTREME_BANDS | 3/3 | REALIZED | B | 544 | 2016-07-10 | 41.85 | 0.4653 | 0.1480 | 0.3173 | [0.2666, 0.3726] | clearly worse | 1.526 | 1.526 | 0.888 | family B (rule ours) |
| AVG_PRICE | 2/2 | REALIZED | B | 544 | 2016-07-10 | 41.85 | 0.9227 | 0.1480 | 0.7747 | [0.7040, 0.8599] | clearly worse | 3.896 | 0.257 | 0.759 | family B (rule ours) |
| INVESTOR_PRICE | 2/2 | REALIZED | B | 544 | 2016-07-10 | 41.85 | 0.6220 | 0.1480 | 0.4740 | [0.4094, 0.5484] | clearly worse | 2.183 | 0.458 | 0.869 | family B (rule ours) |
| MA2Y_MULT | 2/2 | MA_LONG | B | 544 | 2016-07-10 | 41.85 | 0.5215 | 0.1480 | 0.3735 | [0.3063, 0.4474] | clearly worse | 1.686 | 0.593 | 0.849 | family B (rule ours) |
| AHR999 | 2/2 | AHR999 | B | 544 | 2016-07-10 | 41.85 | 0.1491 | 0.1480 | 0.0011 | [-0.0006, 0.0031] | tied | 1.046 | 1.004 | 0.822 | family B (rule ours) |
| PI_CYCLE | 3/3 | MA_CROSS | B | 544 | 2016-07-10 | 41.85 | 0.1482 | 0.1480 | 0.0002 | [-0.0003, 0.0008] | tied | 1.046 | 1.007 | 0.825 | family B (rule ours) |
| PI_CYCLE_BOTTOM | 2/2 | MA_CROSS | B | 544 | 2016-07-10 | 41.85 | 0.1491 | 0.1480 | 0.0011 | [-0.0009, 0.0035] | tied | 1.047 | 1.001 | 0.831 | family B (rule ours) |
| BPT_BANDS | 2/2 | MA_LONG | B | 544 | 2016-07-10 | 41.85 | 0.1483 | 0.1480 | 0.0003 | [-0.0020, 0.0037] | tied | 1.046 | 1.003 | 0.809 | family B (rule ours) |
| EUTHYMIA | 1/1 | PL_CAL | A | 544 | 2016-07-10 | 41.85 | 0.1508 | 0.1480 | 0.0028 | [0.0008, 0.0056] | clearly worse | 1.045 | 0.999 | 0.816 | counted |
| MACD_12_26_9 | 1/1 | TECHNICAL | B | 544 | 2016-07-10 | 41.85 | 0.1472 | 0.1480 | -0.0008 | [-0.0017, 0.0003] | lower | 1.047 | 1.009 | 0.812 | family B (rule ours) |
| BOLLINGER_PB | 1/1 | TECHNICAL | B | 544 | 2016-07-10 | 41.85 | 0.1509 | 0.1480 | 0.0029 | [-0.0005, 0.0066] | tied | 1.054 | 1.000 | 0.838 | family B (rule ours) |
| MA_50_200 | 1/1 | TECHNICAL | B | 544 | 2016-07-10 | 41.85 | 0.1471 | 0.1480 | -0.0009 | [-0.0024, 0.0007] | lower | 1.045 | 1.002 | 0.812 | family B (rule ours) |
| GARCH_11_T | 1/1 | GARCH | A | 544 | 2016-07-10 | 41.85 | 0.1507 | 0.1480 | 0.0027 | [-0.0020, 0.0085] | tied | 1.045 | 1.007 | 0.732 | unverified reimplementation (check failed) |
| TSMOM | 1/1 | MOMENTUM | A | 544 | 2016-07-10 | 41.85 | 0.1505 | 0.1480 | 0.0025 | [0.0004, 0.0052] | clearly worse | 1.044 | 1.008 | 0.822 | unverified reimplementation (no check) |
| NVT_SIGNAL | 1/1 | NVT | B | 544 | 2016-07-10 | 41.85 | 0.1539 | 0.1480 | 0.0059 | [0.0019, 0.0102] | clearly worse | 1.057 | 1.032 | 0.818 | family B (rule ours) |

## 30 d — shipped RW_VOL (W16, 541 origins, score 0.3827) · counted 7 models / 5 kin · reality-check p 0.6750

| id | rev | kin | fam | n | start | eff blocks | score | shipped | diff | 90% CI | bin | miss x | bias x | coverage | counted / shown because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SHIPPED_RW_VOL | -/- | - | control | 541 | - | - | 0.3827 | - | - | - | - | - | - | - | control row |
| C_LINE | 2/2 | PL_CAL | A | 541 | 2016-07-10 | 41.62 | 1.0121 | 0.3827 | 0.6294 | [0.5114, 0.7626] | clearly worse | 1.530 | 1.217 | 0.856 | counted |
| B_LINE | 2/2 | PL_BLOCK | A | 541 | 2016-07-10 | 41.62 | 0.9826 | 0.3827 | 0.5999 | [0.4736, 0.7451] | clearly worse | 1.484 | 1.051 | 0.845 | unverified reimplementation (no check) |
| CYCLE_REPEAT | 3/3 | CYCLE | A | 541 | 2016-07-10 | 41.62 | 0.6069 | 0.3827 | 0.2242 | [0.1701, 0.2954] | clearly worse | 1.222 | 1.015 | 0.876 | unverified reimplementation (no check) |
| PLANC_T1 | 2/2 | PL_QUANT | A | 541 | 2016-07-10 | 41.62 | 0.9760 | 0.3827 | 0.5933 | [0.4767, 0.7241] | clearly worse | 1.465 | 1.026 | 0.839 | unverified reimplementation (no check) |
| PLANC_T3 | 2/2 | PL_QUANT | A | 541 | 2016-07-10 | 41.62 | 0.9130 | 0.3827 | 0.5303 | [0.4238, 0.6495] | clearly worse | 1.453 | 0.926 | 0.850 | unverified reimplementation (no check) |
| PLANC_T4 | 2/2 | PL_DECAY | A | 541 | 2016-07-10 | 41.62 | 0.8440 | 0.3827 | 0.4613 | [0.3605, 0.5700] | clearly worse | 1.417 | 0.869 | 0.828 | unverified reimplementation (no check) |
| PLANC_PERCENTILE | 2/2 | PL_DECAY | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| SANTOSTASI_QUANTILE_GH | 2/2 | PL_QUANT | A | 541 | 2016-07-10 | 41.62 | 0.9760 | 0.3827 | 0.5933 | [0.4767, 0.7241] | clearly worse | 1.465 | 1.026 | 0.839 | unverified reimplementation (no check) |
| SANTOSTASI_PL | 2/2 | PL_CAL | A | 146 | 2024-02-04 | 11.23 | 0.6738 | 0.2910 | 0.3828 | [0.2373, 0.4825] | clearly worse | 1.297 | 0.939 | 0.808 | A-fixed (shown, never counted) |
| DACOINMINSTER | 2/2 | PL_CAL | A | 541 | 2016-07-10 | 41.62 | 0.8023 | 0.3827 | 0.4196 | [0.3389, 0.4999] | clearly worse | 1.439 | 0.746 | 0.835 | A-fixed (shown, never counted) |
| BURGER_CORRIDOR | 2/2 | PL_CAL | A | 376 | 2019-09-08 | 28.92 | 0.8690 | 0.3416 | 0.5275 | [0.4372, 0.5931] | clearly worse | 1.583 | 1.410 | 0.827 | A-fixed (shown, never counted) |
| LPPL_PERRENOD_M1A | 2/2 | LPPL | A | 541 | 2016-07-10 | 41.62 | 1.1719 | 0.3827 | 0.7892 | [0.5416, 1.0528] | clearly worse | 1.446 | 0.994 | 0.678 | counted |
| LPPL_PERRENOD_M1C | 2/2 | LPPL | A | 541 | 2016-07-10 | 41.62 | 0.9753 | 0.3827 | 0.5926 | [0.4268, 0.8041] | clearly worse | 1.509 | 1.084 | 0.713 | counted |
| BAQUERO_ORIGIN_SHIFT | 2/2 | PL_SHIFT | A | 541 | 2016-07-10 | 41.62 | 1.0554 | 0.3827 | 0.6727 | [0.5585, 0.7967] | clearly worse | 1.616 | 1.397 | 0.860 | counted |
| LOGGROWTH_GENERIC | 2/2 | SIGMOID | A | 541 | 2016-07-10 | 41.62 | 0.9326 | 0.3827 | 0.5500 | [0.4585, 0.6610] | clearly worse | 1.512 | 0.703 | 0.889 | unverified reimplementation (check failed) |
| S2F_PLANB | 2/2 | S2F | A | 541 | 2016-07-10 | 41.62 | 1.1591 | 0.3827 | 0.7764 | [0.6229, 0.9419] | clearly worse | 2.270 | 2.270 | 0.756 | unverified reimplementation (check failed) |
| S2F_PLANB_FIXED | 2/2 | S2F | A | 400 | 2019-03-24 | 30.77 | 2.2608 | 0.3457 | 1.9151 | [1.3036, 2.4855] | clearly worse | 2.283 | 2.283 | 0.458 | A-fixed (shown, never counted) |
| S2I | 4/4 | S2F | A | 541 | 2016-07-10 | 41.62 | 1.2962 | 0.3827 | 0.9135 | [0.7227, 1.1245] | clearly worse | 2.266 | 2.230 | 0.712 | unverified reimplementation (no check) |
| RAINBOW_2014 | 2/2 | PL_CAL | A | 541 | 2016-07-10 | 41.62 | 1.8857 | 0.3827 | 1.5030 | [1.3054, 1.6846] | clearly worse | 5.697 | 5.697 | 0.734 | A-fixed (shown, never counted) |
| METCALFE_ADDR | 2/2 | NETWORK | A | 541 | 2016-07-10 | 41.62 | 2.9359 | 0.3827 | 2.5532 | [2.1132, 3.0715] | clearly worse | 5.555 | 0.180 | 0.368 | unverified reimplementation (no check) |
| MONSTER_BITCOIN_COM | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MONSTER_FAIRPRICE | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MULTI_SIGMOID | 2/2 | SIGMOID | A | 541 | 2016-07-10 | 41.62 | 0.9077 | 0.3827 | 0.5250 | [0.4284, 0.6567] | clearly worse | 1.591 | 0.773 | 0.758 | counted |
| HALVING_ANALOG | 2/2 | CYCLE | A | - | - | - | - | - | - | - | - | - | - | - | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| REALIZED_PRICE | 3/3 | REALIZED | B | 541 | 2016-07-10 | 41.62 | 0.5553 | 0.3827 | 0.1727 | [0.1377, 0.2221] | clearly worse | 1.696 | 0.590 | 0.884 | family B (rule ours) |
| MA200W | 3/3 | MA_LONG | B | 541 | 2016-07-10 | 41.62 | 0.5255 | 0.3827 | 0.1428 | [0.0947, 0.2049] | clearly worse | 1.857 | 0.538 | 0.821 | family B (rule ours) |
| MA4Y | 3/3 | MA_LONG | B | 541 | 2016-07-10 | 41.62 | 0.5339 | 0.3827 | 0.1512 | [0.1042, 0.2134] | clearly worse | 1.902 | 0.526 | 0.830 | family B (rule ours) |
| MAYER | 2/2 | MA_SHORT | B | 541 | 2016-07-10 | 41.62 | 0.4315 | 0.3827 | 0.0488 | [0.0343, 0.0719] | clearly worse | 1.186 | 0.873 | 0.808 | family B (rule ours) |
| GOLDEN_RATIO | 3/3 | MA_SHORT | B | 541 | 2016-07-10 | 41.62 | 0.4414 | 0.3827 | 0.0587 | [0.0417, 0.0835] | clearly worse | 1.304 | 0.776 | 0.830 | family B (rule ours) |
| THERMOCAP | 3/3 | MINER_COST | B | 541 | 2016-07-10 | 41.62 | 1.5237 | 0.3827 | 1.1410 | [1.0275, 1.2920] | clearly worse | 8.946 | 0.112 | 0.774 | family B (rule ours) |
| DELTA_CAP | 2/2 | REALIZED | B | 541 | 2016-07-10 | 41.62 | 0.8996 | 0.3827 | 0.5169 | [0.4424, 0.6202] | clearly worse | 2.853 | 0.350 | 0.889 | family B (rule ours) |
| TOP_CAP | 2/2 | REALIZED | B | 541 | 2016-07-10 | 41.62 | 1.6144 | 0.3827 | 1.2317 | [1.0945, 1.3846] | clearly worse | 8.858 | 8.858 | 0.885 | family B (rule ours) |
| MVRV | 2/2 | MVRV | B | 541 | 2016-07-10 | 41.62 | 0.4009 | 0.3827 | 0.0182 | [0.0062, 0.0324] | clearly worse | 1.147 | 0.970 | 0.778 | family B (rule ours) |
| MVRV_Z | 3/3 | MVRV | B | 541 | 2016-07-10 | 41.62 | 0.3960 | 0.3827 | 0.0133 | [0.0010, 0.0305] | clearly worse | 1.145 | 0.964 | 0.787 | family B (rule ours) |
| PUELL | 3/3 | MINER_COST | B | 541 | 2016-07-10 | 41.62 | 0.3776 | 0.3827 | -0.0051 | [-0.0081, -0.0016] | lower | 1.133 | 0.969 | 0.787 | family B (rule ours) |
| HASH_RIBBONS | 3/3 | HASHRATE | B | 541 | 2016-07-10 | 41.62 | 0.3893 | 0.3827 | 0.0066 | [0.0020, 0.0111] | clearly worse | 1.134 | 0.950 | 0.793 | family B (rule ours) |
| FEAR_GREED | 2/2 | SENTIMENT | B | 370 | 2019-10-20 | 28.46 | 0.3448 | 0.3398 | 0.0050 | [-0.0094, 0.0228] | tied | 1.124 | 0.975 | 0.789 | family B (rule ours) |
| M2 | 2/2 | LIQUIDITY | B | 541 | 2016-07-10 | 41.62 | 0.3770 | 0.3827 | -0.0057 | [-0.0181, 0.0106] | lower | 1.137 | 0.967 | 0.800 | family B (rule ours) |
| RSI_14 | 2/2 | TECHNICAL | B | 541 | 2016-07-10 | 41.62 | 0.3569 | 0.3827 | -0.0258 | [-0.0385, -0.0072] | lower | 1.157 | 0.947 | 0.802 | family B (rule ours) |
| DVOL | 2/2 | VOL | C | 255 | 2022-01-02 | 19.62 | 0.2571 | 0.3006 | -0.0434 | [-0.0702, -0.0124] | lower | 1.094 | 0.992 | 0.784 | counted |
| R1 | 1/1 | REGIME | R | 45 | 2018-11-25 | 3.46 | 0.3617 | 0.3626 | -0.0009 | [-0.0514, 0.0528] | lower | 1.121 | 0.935 | 0.756 | not decidable |
| R2 | 1/1 | REGIME | R | 45 | 2018-11-25 | 3.46 | 0.2507 | 0.3626 | -0.1119 | [-0.1809, -0.0678] | lower | 1.091 | 0.972 | 0.889 | not decidable |
| S2F_463D | 2/2 | S2F | A | 541 | 2016-07-10 | 41.62 | 1.1819 | 0.3827 | 0.7992 | [0.6303, 0.9827] | clearly worse | 2.212 | 2.212 | 0.747 | unverified reimplementation (no check) |
| S2FX | 2/2 | S2F | A | 342 | 2020-05-03 | 26.31 | 5.0815 | 0.3235 | 4.7581 | [3.8258, 5.6037] | clearly worse | 12.081 | 12.081 | 0.155 | A-fixed (shown, never counted) |
| HALVING_GEOMEAN | 2/2 | CYCLE | A | 483 | 2017-02-26 | 37.15 | 1.6180 | 0.3817 | 1.2363 | [1.0165, 1.4746] | clearly worse | 4.053 | 4.053 | 0.679 | unverified reimplementation (no check) |
| MVRV_EXTREME_BANDS | 3/3 | REALIZED | B | 541 | 2016-07-10 | 41.62 | 0.5338 | 0.3827 | 0.1511 | [0.1073, 0.2086] | clearly worse | 1.491 | 1.490 | 0.843 | family B (rule ours) |
| AVG_PRICE | 2/2 | REALIZED | B | 541 | 2016-07-10 | 41.62 | 0.9775 | 0.3827 | 0.5948 | [0.5211, 0.7006] | clearly worse | 3.951 | 0.253 | 0.797 | family B (rule ours) |
| INVESTOR_PRICE | 2/2 | REALIZED | B | 541 | 2016-07-10 | 41.62 | 0.7507 | 0.3827 | 0.3680 | [0.3092, 0.4499] | clearly worse | 2.155 | 0.464 | 0.909 | family B (rule ours) |
| MA2Y_MULT | 2/2 | MA_LONG | B | 541 | 2016-07-10 | 41.62 | 0.6231 | 0.3827 | 0.2404 | [0.1697, 0.3334] | clearly worse | 1.662 | 0.602 | 0.806 | family B (rule ours) |
| AHR999 | 2/2 | AHR999 | B | 541 | 2016-07-10 | 41.62 | 0.3727 | 0.3827 | -0.0100 | [-0.0147, -0.0059] | lower | 1.126 | 0.981 | 0.797 | family B (rule ours) |
| PI_CYCLE | 3/3 | MA_CROSS | B | 541 | 2016-07-10 | 41.62 | 0.3766 | 0.3827 | -0.0060 | [-0.0117, -0.0005] | lower | 1.130 | 0.972 | 0.811 | family B (rule ours) |
| PI_CYCLE_BOTTOM | 2/2 | MA_CROSS | B | 541 | 2016-07-10 | 41.62 | 0.3829 | 0.3827 | 0.0002 | [-0.0051, 0.0064] | tied | 1.132 | 0.963 | 0.808 | family B (rule ours) |
| BPT_BANDS | 2/2 | MA_LONG | B | 541 | 2016-07-10 | 41.62 | 0.3989 | 0.3827 | 0.0162 | [-0.0012, 0.0421] | tied | 1.143 | 0.955 | 0.747 | family B (rule ours) |
| EUTHYMIA | 1/1 | PL_CAL | A | 541 | 2016-07-10 | 41.62 | 0.3724 | 0.3827 | -0.0103 | [-0.0190, -0.0013] | lower | 1.129 | 0.982 | 0.815 | counted |
| MACD_12_26_9 | 1/1 | TECHNICAL | B | 541 | 2016-07-10 | 41.62 | 0.3763 | 0.3827 | -0.0064 | [-0.0099, -0.0012] | lower | 1.133 | 0.970 | 0.791 | family B (rule ours) |
| BOLLINGER_PB | 1/1 | TECHNICAL | B | 541 | 2016-07-10 | 41.62 | 0.3622 | 0.3827 | -0.0205 | [-0.0305, -0.0052] | lower | 1.147 | 0.955 | 0.819 | family B (rule ours) |
| MA_50_200 | 1/1 | TECHNICAL | B | 541 | 2016-07-10 | 41.62 | 0.3818 | 0.3827 | -0.0009 | [-0.0033, 0.0013] | lower | 1.133 | 0.965 | 0.799 | family B (rule ours) |
| GARCH_11_T | 1/1 | GARCH | A | 541 | 2016-07-10 | 41.62 | 0.3546 | 0.3827 | -0.0281 | [-0.0532, 0.0023] | lower | 1.132 | 1.014 | 0.651 | unverified reimplementation (check failed) |
| TSMOM | 1/1 | MOMENTUM | A | 541 | 2016-07-10 | 41.62 | 0.3740 | 0.3827 | -0.0087 | [-0.0166, 0.0004] | lower | 1.138 | 1.031 | 0.815 | unverified reimplementation (no check) |
| NVT_SIGNAL | 1/1 | NVT | B | 541 | 2016-07-10 | 41.62 | 0.3906 | 0.3827 | 0.0079 | [0.0009, 0.0167] | clearly worse | 1.133 | 0.989 | 0.802 | family B (rule ours) |

## 90 d — shipped RW_VOL (W16, 533 origins, score 0.7717) · counted 7 models / 5 kin · reality-check p 0.5490

| id | rev | kin | fam | n | start | eff blocks | score | shipped | diff | 90% CI | bin | miss x | bias x | coverage | counted / shown because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SHIPPED_RW_VOL | -/- | - | control | 533 | - | - | 0.7717 | - | - | - | - | - | - | - | control row |
| C_LINE | 2/2 | PL_CAL | A | 533 | 2016-07-10 | 20.5 | 1.0652 | 0.7717 | 0.2935 | [0.1756, 0.4128] | clearly worse | 1.551 | 1.194 | 0.902 | counted |
| B_LINE | 2/2 | PL_BLOCK | A | 533 | 2016-07-10 | 20.5 | 1.0265 | 0.7717 | 0.2548 | [0.1383, 0.3701] | clearly worse | 1.501 | 1.032 | 0.919 | unverified reimplementation (no check) |
| CYCLE_REPEAT | 3/3 | CYCLE | A | 533 | 2016-07-10 | 20.5 | 1.1323 | 0.7717 | 0.3606 | [0.2206, 0.4614] | clearly worse | 1.478 | 1.042 | 0.904 | unverified reimplementation (no check) |
| PLANC_T1 | 2/2 | PL_QUANT | A | 533 | 2016-07-10 | 20.5 | 1.0782 | 0.7717 | 0.3064 | [0.1828, 0.4294] | clearly worse | 1.580 | 1.046 | 0.880 | unverified reimplementation (no check) |
| PLANC_T3 | 2/2 | PL_QUANT | A | 533 | 2016-07-10 | 20.5 | 1.0370 | 0.7717 | 0.2653 | [0.1429, 0.3784] | clearly worse | 1.497 | 0.897 | 0.886 | unverified reimplementation (no check) |
| PLANC_T4 | 2/2 | PL_DECAY | A | 533 | 2016-07-10 | 20.5 | 0.9180 | 0.7717 | 0.1463 | [0.0218, 0.2473] | clearly worse | 1.468 | 0.858 | 0.826 | unverified reimplementation (no check) |
| PLANC_PERCENTILE | 2/2 | PL_DECAY | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| SANTOSTASI_QUANTILE_GH | 2/2 | PL_QUANT | A | 533 | 2016-07-10 | 20.5 | 1.0782 | 0.7717 | 0.3064 | [0.1828, 0.4294] | clearly worse | 1.580 | 1.046 | 0.880 | unverified reimplementation (no check) |
| SANTOSTASI_PL | 2/2 | PL_CAL | A | 138 | 2024-02-04 | 5.31 | 0.7436 | 0.4941 | 0.2495 | [-0.0045, 0.3925] | tied | 1.308 | 0.986 | 0.717 | not decidable |
| DACOINMINSTER | 2/2 | PL_CAL | A | 533 | 2016-07-10 | 20.5 | 0.7989 | 0.7717 | 0.0272 | [-0.0742, 0.1017] | tied | 1.442 | 0.733 | 0.865 | A-fixed (shown, never counted) |
| BURGER_CORRIDOR | 2/2 | PL_CAL | A | 368 | 2019-09-08 | 14.15 | 0.8912 | 0.6627 | 0.2285 | [0.0667, 0.3049] | clearly worse | 1.600 | 1.422 | 0.769 | A-fixed (shown, never counted) |
| LPPL_PERRENOD_M1A | 2/2 | LPPL | A | 533 | 2016-07-10 | 20.5 | 1.2579 | 0.7717 | 0.4862 | [0.2291, 0.7622] | clearly worse | 1.514 | 0.985 | 0.735 | counted |
| LPPL_PERRENOD_M1C | 2/2 | LPPL | A | 533 | 2016-07-10 | 20.5 | 1.2643 | 0.7717 | 0.4926 | [0.3274, 0.7305] | clearly worse | 1.639 | 1.105 | 0.801 | counted |
| BAQUERO_ORIGIN_SHIFT | 2/2 | PL_SHIFT | A | 533 | 2016-07-10 | 20.5 | 1.1107 | 0.7717 | 0.3390 | [0.2183, 0.4588] | clearly worse | 1.653 | 1.376 | 0.891 | counted |
| LOGGROWTH_GENERIC | 2/2 | SIGMOID | A | 533 | 2016-07-10 | 20.5 | 1.1925 | 0.7717 | 0.4207 | [0.3121, 0.5444] | clearly worse | 1.574 | 0.685 | 0.964 | unverified reimplementation (check failed) |
| S2F_PLANB | 2/2 | S2F | A | 533 | 2016-07-10 | 20.5 | 1.2589 | 0.7717 | 0.4872 | [0.2045, 0.7366] | clearly worse | 2.439 | 2.439 | 0.732 | unverified reimplementation (check failed) |
| S2F_PLANB_FIXED | 2/2 | S2F | A | 392 | 2019-03-24 | 15.08 | 2.4586 | 0.6839 | 1.7747 | [0.7744, 2.5375] | clearly worse | 2.455 | 2.455 | 0.436 | A-fixed (shown, never counted) |
| S2I | 4/4 | S2F | A | 533 | 2016-07-10 | 20.5 | 1.3902 | 0.7717 | 0.6184 | [0.3009, 0.9070] | clearly worse | 2.344 | 2.322 | 0.720 | unverified reimplementation (no check) |
| RAINBOW_2014 | 2/2 | PL_CAL | A | 533 | 2016-07-10 | 20.5 | 1.8942 | 0.7717 | 1.1225 | [0.8130, 1.3198] | clearly worse | 5.684 | 5.684 | 0.726 | A-fixed (shown, never counted) |
| METCALFE_ADDR | 2/2 | NETWORK | A | 533 | 2016-07-10 | 20.5 | 2.5865 | 0.7717 | 1.8147 | [1.2586, 2.4533] | clearly worse | 5.672 | 0.176 | 0.448 | unverified reimplementation (no check) |
| MONSTER_BITCOIN_COM | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MONSTER_FAIRPRICE | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MULTI_SIGMOID | 2/2 | SIGMOID | A | 533 | 2016-07-10 | 20.5 | 1.1736 | 0.7717 | 0.4019 | [0.3227, 0.5212] | clearly worse | 1.794 | 0.716 | 0.865 | counted |
| HALVING_ANALOG | 2/2 | CYCLE | A | - | - | - | - | - | - | - | - | - | - | - | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| REALIZED_PRICE | 3/3 | REALIZED | B | 533 | 2016-07-10 | 20.5 | 0.9416 | 0.7717 | 0.1698 | [0.1106, 0.2417] | clearly worse | 1.724 | 0.585 | 0.895 | family B (rule ours) |
| MA200W | 3/3 | MA_LONG | B | 533 | 2016-07-10 | 20.5 | 0.8946 | 0.7717 | 0.1229 | [-0.0407, 0.3444] | tied | 1.810 | 0.562 | 0.803 | family B (rule ours) |
| MA4Y | 3/3 | MA_LONG | B | 530 | 2016-07-31 | 20.38 | 0.9019 | 0.7710 | 0.1309 | [-0.0362, 0.3580] | tied | 1.836 | 0.553 | 0.819 | family B (rule ours) |
| MAYER | 2/2 | MA_SHORT | B | 533 | 2016-07-10 | 20.5 | 0.9209 | 0.7717 | 0.1491 | [0.1190, 0.1976] | clearly worse | 1.388 | 0.905 | 0.878 | family B (rule ours) |
| GOLDEN_RATIO | 3/3 | MA_SHORT | B | 533 | 2016-07-10 | 20.5 | 0.9061 | 0.7717 | 0.1344 | [0.1024, 0.1779] | clearly worse | 1.443 | 0.784 | 0.863 | family B (rule ours) |
| THERMOCAP | 3/3 | MINER_COST | B | 533 | 2016-07-10 | 20.5 | 1.7450 | 0.7717 | 0.9733 | [0.8038, 1.1318] | clearly worse | 9.501 | 0.105 | 0.811 | family B (rule ours) |
| DELTA_CAP | 2/2 | REALIZED | B | 533 | 2016-07-10 | 20.5 | 1.2948 | 0.7717 | 0.5231 | [0.3890, 0.6962] | clearly worse | 2.809 | 0.356 | 0.910 | family B (rule ours) |
| TOP_CAP | 2/2 | REALIZED | B | 533 | 2016-07-10 | 20.5 | 1.6912 | 0.7717 | 0.9195 | [0.7646, 1.0957] | clearly worse | 8.699 | 8.699 | 0.867 | family B (rule ours) |
| MVRV | 2/2 | MVRV | B | 533 | 2016-07-10 | 20.5 | 0.8297 | 0.7717 | 0.0580 | [0.0224, 0.1034] | clearly worse | 1.308 | 0.911 | 0.818 | family B (rule ours) |
| MVRV_Z | 3/3 | MVRV | B | 533 | 2016-07-10 | 20.5 | 0.8063 | 0.7717 | 0.0346 | [0.0057, 0.0708] | clearly worse | 1.296 | 0.912 | 0.837 | family B (rule ours) |
| PUELL | 3/3 | MINER_COST | B | 533 | 2016-07-10 | 20.5 | 0.7960 | 0.7717 | 0.0243 | [0.0037, 0.0417] | clearly worse | 1.282 | 0.936 | 0.857 | family B (rule ours) |
| HASH_RIBBONS | 3/3 | HASHRATE | B | 533 | 2016-07-10 | 20.5 | 0.7805 | 0.7717 | 0.0088 | [0.0033, 0.0138] | clearly worse | 1.295 | 0.911 | 0.841 | family B (rule ours) |
| FEAR_GREED | 2/2 | SENTIMENT | B | 345 | 2020-02-16 | 13.27 | 0.6575 | 0.6626 | -0.0051 | [-0.1260, 0.1453] | lower | 1.254 | 0.948 | 0.759 | family B (rule ours) |
| M2 | 2/2 | LIQUIDITY | B | 533 | 2016-07-10 | 20.5 | 0.7899 | 0.7717 | 0.0182 | [-0.0191, 0.0719] | tied | 1.329 | 0.902 | 0.848 | family B (rule ours) |
| RSI_14 | 2/2 | TECHNICAL | B | 533 | 2016-07-10 | 20.5 | 0.7388 | 0.7717 | -0.0329 | [-0.0633, -0.0132] | lower | 1.314 | 0.891 | 0.835 | family B (rule ours) |
| DVOL | 2/2 | VOL | C | 247 | 2022-01-02 | 9.5 | 0.4436 | 0.5526 | -0.1091 | [-0.1997, -0.0138] | lower | 1.208 | 0.994 | 0.761 | counted |
| R1 | 1/1 | REGIME | R | 45 | 2018-11-25 | 1.73 | 0.8144 | 0.7744 | 0.0400 | [-0.2470, 0.3935] | tied | 1.249 | 0.802 | 0.644 | not decidable |
| R2 | 1/1 | REGIME | R | 45 | 2018-11-25 | 1.73 | 0.5278 | 0.7744 | -0.2466 | [-0.5337, -0.1065] | lower | 1.316 | 0.894 | 0.756 | not decidable |
| S2F_463D | 2/2 | S2F | A | 533 | 2016-07-10 | 20.5 | 1.2501 | 0.7717 | 0.4783 | [0.1713, 0.7477] | clearly worse | 2.409 | 2.409 | 0.750 | unverified reimplementation (no check) |
| S2FX | 2/2 | S2F | A | 334 | 2020-05-03 | 12.85 | 5.2466 | 0.6456 | 4.6009 | [3.1583, 5.7419] | clearly worse | 12.488 | 12.488 | 0.159 | A-fixed (shown, never counted) |
| HALVING_GEOMEAN | 2/2 | CYCLE | A | 448 | 2017-04-30 | 17.23 | 1.7680 | 0.7860 | 0.9820 | [0.6084, 1.4150] | clearly worse | 4.197 | 4.197 | 0.634 | unverified reimplementation (no check) |
| MVRV_EXTREME_BANDS | 3/3 | REALIZED | B | 533 | 2016-07-10 | 20.5 | 0.7967 | 0.7717 | 0.0249 | [-0.0357, 0.1086] | tied | 1.469 | 1.408 | 0.865 | family B (rule ours) |
| AVG_PRICE | 2/2 | REALIZED | B | 533 | 2016-07-10 | 20.5 | 1.2099 | 0.7717 | 0.4382 | [0.3325, 0.5395] | clearly worse | 4.023 | 0.249 | 0.857 | family B (rule ours) |
| INVESTOR_PRICE | 2/2 | REALIZED | B | 533 | 2016-07-10 | 20.5 | 1.1582 | 0.7717 | 0.3865 | [0.2757, 0.5334] | clearly worse | 2.114 | 0.473 | 0.901 | family B (rule ours) |
| MA2Y_MULT | 2/2 | MA_LONG | B | 533 | 2016-07-10 | 20.5 | 0.8900 | 0.7717 | 0.1183 | [0.0669, 0.1686] | clearly worse | 1.562 | 0.643 | 0.871 | family B (rule ours) |
| AHR999 | 2/2 | AHR999 | B | 533 | 2016-07-10 | 20.5 | 0.7106 | 0.7717 | -0.0611 | [-0.0996, -0.0247] | lower | 1.263 | 0.984 | 0.863 | family B (rule ours) |
| PI_CYCLE | 3/3 | MA_CROSS | B | 533 | 2016-07-10 | 20.5 | 0.7894 | 0.7717 | 0.0177 | [-0.0048, 0.0370] | tied | 1.290 | 0.921 | 0.872 | family B (rule ours) |
| PI_CYCLE_BOTTOM | 2/2 | MA_CROSS | B | 533 | 2016-07-10 | 20.5 | 0.7298 | 0.7717 | -0.0420 | [-0.0760, -0.0059] | lower | 1.305 | 0.911 | 0.861 | family B (rule ours) |
| BPT_BANDS | 2/2 | MA_LONG | B | 530 | 2016-07-31 | 20.38 | 0.8825 | 0.7710 | 0.1114 | [-0.0063, 0.2960] | tied | 1.315 | 0.905 | 0.770 | family B (rule ours) |
| EUTHYMIA | 1/1 | PL_CAL | A | 533 | 2016-07-10 | 20.5 | 0.7356 | 0.7717 | -0.0361 | [-0.0831, 0.0078] | lower | 1.313 | 0.971 | 0.880 | counted |
| MACD_12_26_9 | 1/1 | TECHNICAL | B | 533 | 2016-07-10 | 20.5 | 0.7627 | 0.7717 | -0.0090 | [-0.0139, -0.0041] | lower | 1.274 | 0.912 | 0.826 | family B (rule ours) |
| BOLLINGER_PB | 1/1 | TECHNICAL | B | 533 | 2016-07-10 | 20.5 | 0.7294 | 0.7717 | -0.0423 | [-0.0597, -0.0281] | lower | 1.304 | 0.897 | 0.827 | family B (rule ours) |
| MA_50_200 | 1/1 | TECHNICAL | B | 533 | 2016-07-10 | 20.5 | 0.7764 | 0.7717 | 0.0047 | [-0.0066, 0.0145] | tied | 1.294 | 0.919 | 0.854 | family B (rule ours) |
| GARCH_11_T | 1/1 | GARCH | A | 533 | 2016-07-10 | 20.5 | 0.6696 | 0.7717 | -0.1021 | [-0.1777, -0.0102] | lower | 1.309 | 1.062 | 0.651 | unverified reimplementation (check failed) |
| TSMOM | 1/1 | MOMENTUM | A | 533 | 2016-07-10 | 20.5 | 0.7654 | 0.7717 | -0.0063 | [-0.0423, 0.0319] | lower | 1.346 | 1.141 | 0.891 | unverified reimplementation (no check) |
| NVT_SIGNAL | 1/1 | NVT | B | 533 | 2016-07-10 | 20.5 | 0.8076 | 0.7717 | 0.0359 | [0.0121, 0.0615] | clearly worse | 1.311 | 0.896 | 0.863 | family B (rule ours) |

## 180 d — shipped B_ENS (W16, 520 origins, score 0.1185) · counted 6 models / 4 kin · reality-check p 0.9980

| id | rev | kin | fam | n | start | eff blocks | score | shipped | diff | 90% CI | bin | miss x | bias x | coverage | counted / shown because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SHIPPED_B_ENS | -/- | - | control | 520 | - | - | 0.1185 | - | - | - | - | - | - | - | control row |
| C_LINE | 2/2 | PL_CAL | A | 520 | 2016-07-10 | 20.0 | 0.1957 | 0.1185 | 0.0772 | [0.0100, 0.1395] | clearly worse | 1.569 | 1.185 | - | counted |
| B_LINE | 2/2 | PL_BLOCK | A | 520 | 2016-07-10 | 20.0 | 0.1769 | 0.1185 | 0.0584 | [0.0007, 0.0979] | clearly worse | 1.503 | 1.013 | - | ours at this length |
| CYCLE_REPEAT | 3/3 | CYCLE | A | 520 | 2016-07-10 | 20.0 | 0.2099 | 0.1185 | 0.0914 | [0.0604, 0.1270] | clearly worse | 1.621 | 1.121 | - | ours at this length |
| PLANC_T1 | 2/2 | PL_QUANT | A | 520 | 2016-07-10 | 20.0 | 0.2212 | 0.1185 | 0.1027 | [0.0057, 0.1616] | clearly worse | 1.664 | 1.007 | - | unverified reimplementation (no check) |
| PLANC_T3 | 2/2 | PL_QUANT | A | 520 | 2016-07-10 | 20.0 | 0.1894 | 0.1185 | 0.0709 | [0.0243, 0.1273] | clearly worse | 1.547 | 0.865 | - | unverified reimplementation (no check) |
| PLANC_T4 | 2/2 | PL_DECAY | A | 520 | 2016-07-10 | 20.0 | 0.1731 | 0.1185 | 0.0546 | [0.0150, 0.1162] | clearly worse | 1.490 | 0.829 | - | unverified reimplementation (no check) |
| PLANC_PERCENTILE | 2/2 | PL_DECAY | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| SANTOSTASI_QUANTILE_GH | 2/2 | PL_QUANT | A | 520 | 2016-07-10 | 20.0 | 0.2212 | 0.1185 | 0.1027 | [0.0057, 0.1616] | clearly worse | 1.664 | 1.007 | - | unverified reimplementation (no check) |
| SANTOSTASI_PL | 2/2 | PL_CAL | A | 125 | 2024-02-04 | 4.81 | 0.1267 | 0.0845 | 0.0422 | [-0.0279, 0.0903] | tied | 1.339 | 1.034 | - | not decidable |
| DACOINMINSTER | 2/2 | PL_CAL | A | 520 | 2016-07-10 | 20.0 | 0.1609 | 0.1185 | 0.0424 | [-0.0073, 0.1251] | tied | 1.448 | 0.715 | - | A-fixed (shown, never counted) |
| BURGER_CORRIDOR | 2/2 | PL_CAL | A | 355 | 2019-09-08 | 13.65 | 0.2097 | 0.1049 | 0.1049 | [0.0439, 0.1655] | clearly worse | 1.621 | 1.447 | - | A-fixed (shown, never counted) |
| LPPL_PERRENOD_M1A | 2/2 | LPPL | A | 520 | 2016-07-10 | 20.0 | 0.2075 | 0.1185 | 0.0890 | [0.0264, 0.1985] | clearly worse | 1.613 | 0.971 | - | counted |
| LPPL_PERRENOD_M1C | 2/2 | LPPL | A | 520 | 2016-07-10 | 20.0 | 0.2588 | 0.1185 | 0.1403 | [0.0842, 0.2233] | clearly worse | 1.815 | 1.161 | - | counted |
| BAQUERO_ORIGIN_SHIFT | 2/2 | PL_SHIFT | A | 520 | 2016-07-10 | 20.0 | 0.2236 | 0.1185 | 0.1051 | [0.0452, 0.1690] | clearly worse | 1.673 | 1.379 | - | counted |
| LOGGROWTH_GENERIC | 2/2 | SIGMOID | A | 520 | 2016-07-10 | 20.0 | 0.2209 | 0.1185 | 0.1024 | [0.0288, 0.1707] | clearly worse | 1.663 | 0.645 | - | unverified reimplementation (check failed) |
| S2F_PLANB | 2/2 | S2F | A | 520 | 2016-07-10 | 20.0 | 0.4109 | 0.1185 | 0.2924 | [0.1187, 0.3810] | clearly worse | 2.576 | 2.576 | - | unverified reimplementation (check failed) |
| S2F_PLANB_FIXED | 2/2 | S2F | A | 379 | 2019-03-24 | 14.58 | 0.4085 | 0.1051 | 0.3034 | [0.0835, 0.4400] | clearly worse | 2.562 | 2.562 | - | A-fixed (shown, never counted) |
| S2I | 4/4 | S2F | A | 520 | 2016-07-10 | 20.0 | 0.3771 | 0.1185 | 0.2586 | [0.1251, 0.4045] | clearly worse | 2.383 | 2.383 | - | unverified reimplementation (no check) |
| RAINBOW_2014 | 2/2 | PL_CAL | A | 520 | 2016-07-10 | 20.0 | 0.7507 | 0.1185 | 0.6322 | [0.4778, 0.6983] | clearly worse | 5.633 | 5.633 | - | A-fixed (shown, never counted) |
| METCALFE_ADDR | 2/2 | NETWORK | A | 520 | 2016-07-10 | 20.0 | 0.7960 | 0.1185 | 0.6775 | [0.5768, 0.8328] | clearly worse | 6.251 | 0.160 | - | unverified reimplementation (no check) |
| MONSTER_BITCOIN_COM | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MONSTER_FAIRPRICE | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MULTI_SIGMOID | 2/2 | SIGMOID | A | 520 | 2016-07-10 | 20.0 | 0.2987 | 0.1185 | 0.1802 | [0.0800, 0.2759] | clearly worse | 1.989 | 0.675 | - | counted |
| HALVING_ANALOG | 2/2 | CYCLE | A | - | - | - | - | - | - | - | - | - | - | - | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| REALIZED_PRICE | 3/3 | REALIZED | B | 520 | 2016-07-10 | 20.0 | 0.2880 | 0.1185 | 0.1695 | [0.1071, 0.2359] | clearly worse | 1.941 | 0.584 | - | family B (rule ours) |
| MA200W | 3/3 | MA_LONG | B | 520 | 2016-07-10 | 20.0 | 0.2799 | 0.1185 | 0.1614 | [0.1101, 0.2039] | clearly worse | 1.905 | 0.560 | - | family B (rule ours) |
| MA4Y | 3/3 | MA_LONG | B | 520 | 2016-07-10 | 20.0 | 0.2796 | 0.1185 | 0.1611 | [0.1140, 0.2104] | clearly worse | 1.904 | 0.549 | - | family B (rule ours) |
| MAYER | 2/2 | MA_SHORT | B | 520 | 2016-07-10 | 20.0 | 0.2690 | 0.1185 | 0.1505 | [0.0669, 0.2330] | clearly worse | 1.858 | 0.963 | - | family B (rule ours) |
| GOLDEN_RATIO | 3/3 | MA_SHORT | B | 520 | 2016-07-10 | 20.0 | 0.2468 | 0.1185 | 0.1284 | [0.0753, 0.2345] | clearly worse | 1.765 | 0.786 | - | family B (rule ours) |
| THERMOCAP | 3/3 | MINER_COST | B | 520 | 2016-07-10 | 20.0 | 1.0413 | 0.1185 | 0.9228 | [0.8376, 1.0058] | clearly worse | 10.999 | 0.091 | - | family B (rule ours) |
| DELTA_CAP | 2/2 | REALIZED | B | 520 | 2016-07-10 | 20.0 | 0.4603 | 0.1185 | 0.3419 | [0.2206, 0.4253] | clearly worse | 2.886 | 0.356 | - | family B (rule ours) |
| TOP_CAP | 2/2 | REALIZED | B | 520 | 2016-07-10 | 20.0 | 0.9066 | 0.1185 | 0.7881 | [0.6947, 0.8604] | clearly worse | 8.064 | 8.064 | - | family B (rule ours) |
| MVRV | 2/2 | MVRV | B | 520 | 2016-07-10 | 20.0 | 0.1343 | 0.1185 | 0.0158 | [-0.0022, 0.0377] | tied | 1.362 | 1.083 | - | family B (rule ours) |
| MVRV_Z | 3/3 | MVRV | B | 520 | 2016-07-10 | 20.0 | 0.1265 | 0.1185 | 0.0080 | [-0.0096, 0.0259] | tied | 1.338 | 1.062 | - | family B (rule ours) |
| PUELL | 3/3 | MINER_COST | B | 520 | 2016-07-10 | 20.0 | 0.1197 | 0.1185 | 0.0012 | [-0.0096, 0.0174] | tied | 1.317 | 0.998 | - | family B (rule ours) |
| HASH_RIBBONS | 3/3 | HASHRATE | B | 520 | 2016-07-10 | 20.0 | 0.1178 | 0.1185 | -0.0007 | [-0.0083, 0.0100] | lower | 1.312 | 1.020 | - | family B (rule ours) |
| FEAR_GREED | 2/2 | SENTIMENT | B | 360 | 2019-08-04 | 13.85 | 0.1007 | 0.1049 | -0.0042 | [-0.0092, 0.0048] | lower | 1.261 | 1.125 | - | family B (rule ours) |
| M2 | 2/2 | LIQUIDITY | B | 520 | 2016-07-10 | 20.0 | 0.1317 | 0.1185 | 0.0132 | [-0.0050, 0.0381] | tied | 1.354 | 1.037 | - | family B (rule ours) |
| RSI_14 | 2/2 | TECHNICAL | B | 520 | 2016-07-10 | 20.0 | 0.1209 | 0.1185 | 0.0024 | [-0.0047, 0.0143] | tied | 1.321 | 1.030 | - | family B (rule ours) |
| DVOL | 2/2 | VOL | C | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| R1 | 1/1 | REGIME | R | 45 | 2018-11-25 | 1.73 | 0.2499 | 0.1158 | 0.1341 | [0.0719, 0.1787] | clearly worse | 1.778 | 0.562 | - | not decidable |
| R2 | 1/1 | REGIME | R | 45 | 2018-11-25 | 1.73 | 0.1699 | 0.1158 | 0.0541 | [-0.0643, 0.1238] | tied | 1.479 | 0.935 | - | not decidable |
| S2F_463D | 2/2 | S2F | A | 520 | 2016-07-10 | 20.0 | 0.4252 | 0.1185 | 0.3067 | [0.1343, 0.3963] | clearly worse | 2.662 | 2.662 | - | unverified reimplementation (no check) |
| S2FX | 2/2 | S2F | A | 321 | 2020-05-03 | 12.35 | 1.1148 | 0.1087 | 1.0061 | [0.8144, 1.2953] | clearly worse | 13.027 | 13.027 | - | A-fixed (shown, never counted) |
| HALVING_GEOMEAN | 2/2 | CYCLE | A | 451 | 2016-07-10 | 17.35 | 0.6508 | 0.1229 | 0.5279 | [0.3907, 0.6176] | clearly worse | 4.475 | 4.475 | - | unverified reimplementation (no check) |
| MVRV_EXTREME_BANDS | 3/3 | REALIZED | B | 520 | 2016-07-10 | 20.0 | 0.2047 | 0.1185 | 0.0862 | [0.0246, 0.1805] | clearly worse | 1.602 | 1.309 | - | family B (rule ours) |
| AVG_PRICE | 2/2 | REALIZED | B | 520 | 2016-07-10 | 20.0 | 0.6375 | 0.1185 | 0.5190 | [0.4516, 0.6043] | clearly worse | 4.340 | 0.230 | - | family B (rule ours) |
| INVESTOR_PRICE | 2/2 | REALIZED | B | 520 | 2016-07-10 | 20.0 | 0.3417 | 0.1185 | 0.2232 | [0.1595, 0.2933] | clearly worse | 2.197 | 0.484 | - | family B (rule ours) |
| MA2Y_MULT | 2/2 | MA_LONG | B | 520 | 2016-07-10 | 20.0 | 0.2539 | 0.1185 | 0.1355 | [0.0862, 0.1900] | clearly worse | 1.795 | 0.645 | - | family B (rule ours) |
| AHR999 | 2/2 | AHR999 | B | 520 | 2016-07-10 | 20.0 | 0.1212 | 0.1185 | 0.0027 | [-0.0021, 0.0141] | tied | 1.322 | 1.067 | - | family B (rule ours) |
| PI_CYCLE | 3/3 | MA_CROSS | B | 520 | 2016-07-10 | 20.0 | 0.1360 | 0.1185 | 0.0175 | [-0.0043, 0.0461] | tied | 1.368 | 0.985 | - | family B (rule ours) |
| PI_CYCLE_BOTTOM | 2/2 | MA_CROSS | B | 520 | 2016-07-10 | 20.0 | 0.1236 | 0.1185 | 0.0051 | [-0.0104, 0.0277] | tied | 1.329 | 1.038 | - | family B (rule ours) |
| BPT_BANDS | 2/2 | MA_LONG | B | 520 | 2016-07-10 | 20.0 | 0.1396 | 0.1185 | 0.0211 | [0.0042, 0.0446] | clearly worse | 1.379 | 1.000 | - | family B (rule ours) |
| EUTHYMIA | 1/1 | PL_CAL | A | 520 | 2016-07-10 | 20.0 | 0.1577 | 0.1185 | 0.0392 | [0.0049, 0.1141] | clearly worse | 1.438 | 0.907 | - | counted |
| MACD_12_26_9 | 1/1 | TECHNICAL | B | 520 | 2016-07-10 | 20.0 | 0.1173 | 0.1185 | -0.0012 | [-0.0022, 0.0020] | lower | 1.310 | 1.082 | - | family B (rule ours) |
| BOLLINGER_PB | 1/1 | TECHNICAL | B | 520 | 2016-07-10 | 20.0 | 0.1208 | 0.1185 | 0.0023 | [-0.0034, 0.0122] | tied | 1.321 | 1.056 | - | family B (rule ours) |
| MA_50_200 | 1/1 | TECHNICAL | B | 520 | 2016-07-10 | 20.0 | 0.1326 | 0.1185 | 0.0141 | [-0.0067, 0.0426] | tied | 1.357 | 0.952 | - | family B (rule ours) |
| GARCH_11_T | 1/1 | GARCH | A | 520 | 2016-07-10 | 20.0 | 0.1816 | 0.1185 | 0.0631 | [0.0213, 0.1299] | clearly worse | 1.519 | 1.092 | - | unverified reimplementation (check failed) |
| TSMOM | 1/1 | MOMENTUM | A | 520 | 2016-07-10 | 20.0 | 0.1909 | 0.1185 | 0.0724 | [0.0262, 0.1616] | clearly worse | 1.552 | 1.238 | - | unverified reimplementation (no check) |
| NVT_SIGNAL | 1/1 | NVT | B | 520 | 2016-07-10 | 20.0 | 0.1033 | 0.1185 | -0.0152 | [-0.0369, 0.0139] | lower | 1.269 | 0.919 | - | family B (rule ours) |

## 365 d — shipped B_ENS (W16, 493 origins, score 0.1329) · counted 6 models / 4 kin · reality-check p 1.0000

| id | rev | kin | fam | n | start | eff blocks | score | shipped | diff | 90% CI | bin | miss x | bias x | coverage | counted / shown because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SHIPPED_B_ENS | -/- | - | control | 493 | - | - | 0.1329 | - | - | - | - | - | - | - | control row |
| C_LINE | 2/2 | PL_CAL | A | 493 | 2016-07-10 | 9.3 | 0.2026 | 0.1329 | 0.0697 | [0.0009, 0.1149] | clearly worse | 1.594 | 1.176 | - | counted |
| B_LINE | 2/2 | PL_BLOCK | A | 493 | 2016-07-10 | 9.3 | 0.1799 | 0.1329 | 0.0470 | [-0.0189, 0.0896] | tied | 1.513 | 0.990 | - | ours at this length |
| CYCLE_REPEAT | 3/3 | CYCLE | A | 493 | 2016-07-10 | 9.3 | 0.2558 | 0.1329 | 0.1229 | [0.0337, 0.1938] | clearly worse | 1.802 | 1.058 | - | ours at this length |
| PLANC_T1 | 2/2 | PL_QUANT | A | 493 | 2016-07-10 | 9.3 | 0.2128 | 0.1329 | 0.0799 | [-0.0088, 0.1491] | tied | 1.632 | 1.032 | - | unverified reimplementation (no check) |
| PLANC_T3 | 2/2 | PL_QUANT | A | 493 | 2016-07-10 | 9.3 | 0.1988 | 0.1329 | 0.0659 | [-0.0098, 0.1129] | tied | 1.581 | 0.858 | - | unverified reimplementation (no check) |
| PLANC_T4 | 2/2 | PL_DECAY | A | 493 | 2016-07-10 | 9.3 | 0.1814 | 0.1329 | 0.0485 | [-0.0105, 0.1034] | tied | 1.518 | 0.785 | - | unverified reimplementation (no check) |
| PLANC_PERCENTILE | 2/2 | PL_DECAY | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| SANTOSTASI_QUANTILE_GH | 2/2 | PL_QUANT | A | 493 | 2016-07-10 | 9.3 | 0.2128 | 0.1329 | 0.0799 | [-0.0088, 0.1491] | tied | 1.632 | 1.032 | - | unverified reimplementation (no check) |
| SANTOSTASI_PL | 2/2 | PL_CAL | A | 98 | 2024-02-04 | 1.85 | 0.1362 | 0.0821 | 0.0541 | [-0.1089, 0.0846] | tied | 1.368 | 1.128 | - | not decidable |
| DACOINMINSTER | 2/2 | PL_CAL | A | 493 | 2016-07-10 | 9.3 | 0.1678 | 0.1329 | 0.0349 | [-0.0346, 0.1234] | tied | 1.472 | 0.706 | - | A-fixed (shown, never counted) |
| BURGER_CORRIDOR | 2/2 | PL_CAL | A | 328 | 2019-09-08 | 6.19 | 0.2143 | 0.1167 | 0.0977 | [0.0128, 0.1456] | clearly worse | 1.638 | 1.394 | - | not decidable |
| LPPL_PERRENOD_M1A | 2/2 | LPPL | A | 493 | 2016-07-10 | 9.3 | 0.2749 | 0.1329 | 0.1420 | [0.0148, 0.2971] | clearly worse | 1.883 | 0.924 | - | counted |
| LPPL_PERRENOD_M1C | 2/2 | LPPL | A | 493 | 2016-07-10 | 9.3 | 0.3682 | 0.1329 | 0.2353 | [0.1214, 0.3674] | clearly worse | 2.335 | 1.172 | - | counted |
| BAQUERO_ORIGIN_SHIFT | 2/2 | PL_SHIFT | A | 493 | 2016-07-10 | 9.3 | 0.2334 | 0.1329 | 0.1006 | [0.0356, 0.1502] | clearly worse | 1.712 | 1.403 | - | counted |
| LOGGROWTH_GENERIC | 2/2 | SIGMOID | A | 493 | 2016-07-10 | 9.3 | 0.2285 | 0.1329 | 0.0956 | [0.0340, 0.2079] | clearly worse | 1.692 | 0.622 | - | unverified reimplementation (check failed) |
| S2F_PLANB | 2/2 | S2F | A | 493 | 2016-07-10 | 9.3 | 0.4437 | 0.1329 | 0.3108 | [0.0971, 0.4402] | clearly worse | 2.778 | 2.778 | - | unverified reimplementation (check failed) |
| S2F_PLANB_FIXED | 2/2 | S2F | A | 352 | 2019-03-24 | 6.64 | 0.4480 | 0.1201 | 0.3278 | [0.0606, 0.5283] | clearly worse | 2.805 | 2.805 | - | not decidable |
| S2I | 4/4 | S2F | A | 493 | 2016-07-10 | 9.3 | 0.4167 | 0.1329 | 0.2838 | [0.0981, 0.4736] | clearly worse | 2.610 | 2.610 | - | unverified reimplementation (no check) |
| RAINBOW_2014 | 2/2 | PL_CAL | A | 493 | 2016-07-10 | 9.3 | 0.7553 | 0.1329 | 0.6224 | [0.4098, 0.7235] | clearly worse | 5.692 | 5.692 | - | A-fixed (shown, never counted) |
| METCALFE_ADDR | 2/2 | NETWORK | A | 493 | 2016-07-10 | 9.3 | 0.8809 | 0.1329 | 0.7480 | [0.6303, 0.9178] | clearly worse | 7.601 | 0.132 | - | unverified reimplementation (no check) |
| MONSTER_BITCOIN_COM | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MONSTER_FAIRPRICE | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MULTI_SIGMOID | 2/2 | SIGMOID | A | 493 | 2016-07-10 | 9.3 | 0.3435 | 0.1329 | 0.2107 | [0.1112, 0.3545] | clearly worse | 2.206 | 0.554 | - | counted |
| HALVING_ANALOG | 2/2 | CYCLE | A | - | - | - | - | - | - | - | - | - | - | - | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| REALIZED_PRICE | 3/3 | REALIZED | B | 493 | 2016-07-10 | 9.3 | 0.4295 | 0.1329 | 0.2966 | [0.2076, 0.4005] | clearly worse | 2.689 | 0.510 | - | family B (rule ours) |
| MA200W | 3/3 | MA_LONG | B | 493 | 2016-07-10 | 9.3 | 0.3132 | 0.1329 | 0.1803 | [0.0770, 0.2435] | clearly worse | 2.057 | 0.640 | - | family B (rule ours) |
| MA4Y | 3/3 | MA_LONG | B | 492 | 2016-07-17 | 9.28 | 0.3004 | 0.1319 | 0.1685 | [0.0789, 0.2507] | clearly worse | 1.997 | 0.630 | - | family B (rule ours) |
| MAYER | 2/2 | MA_SHORT | B | 493 | 2016-07-10 | 9.3 | 0.4309 | 0.1329 | 0.2980 | [0.2284, 0.4207] | clearly worse | 2.697 | 0.895 | - | family B (rule ours) |
| GOLDEN_RATIO | 3/3 | MA_SHORT | B | 493 | 2016-07-10 | 9.3 | 0.4743 | 0.1329 | 0.3414 | [0.2581, 0.4574] | clearly worse | 2.980 | 0.806 | - | family B (rule ours) |
| THERMOCAP | 3/3 | MINER_COST | B | 493 | 2016-07-10 | 9.3 | 1.1752 | 0.1329 | 1.0424 | [0.7849, 1.2003] | clearly worse | 14.971 | 0.067 | - | family B (rule ours) |
| DELTA_CAP | 2/2 | REALIZED | B | 493 | 2016-07-10 | 9.3 | 0.5561 | 0.1329 | 0.4232 | [0.3354, 0.6707] | clearly worse | 3.598 | 0.320 | - | family B (rule ours) |
| TOP_CAP | 2/2 | REALIZED | B | 493 | 2016-07-10 | 9.3 | 0.8326 | 0.1329 | 0.6997 | [0.5109, 0.9532] | clearly worse | 6.802 | 6.802 | - | family B (rule ours) |
| MVRV | 2/2 | MVRV | B | 493 | 2016-07-10 | 9.3 | 0.1604 | 0.1329 | 0.0275 | [0.0013, 0.0548] | clearly worse | 1.447 | 1.060 | - | family B (rule ours) |
| MVRV_Z | 3/3 | MVRV | B | 493 | 2016-07-10 | 9.3 | 0.1505 | 0.1329 | 0.0176 | [0.0012, 0.0449] | clearly worse | 1.414 | 1.057 | - | family B (rule ours) |
| PUELL | 3/3 | MINER_COST | B | 493 | 2016-07-10 | 9.3 | 0.1358 | 0.1329 | 0.0030 | [-0.0081, 0.0116] | tied | 1.367 | 1.077 | - | family B (rule ours) |
| HASH_RIBBONS | 3/3 | HASHRATE | B | 493 | 2016-07-10 | 9.3 | 0.1699 | 0.1329 | 0.0370 | [0.0075, 0.0636] | clearly worse | 1.479 | 1.242 | - | family B (rule ours) |
| FEAR_GREED | 2/2 | SENTIMENT | B | 307 | 2020-02-02 | 5.79 | 0.1235 | 0.1167 | 0.0068 | [-0.0150, 0.0503] | tied | 1.329 | 1.105 | - | not decidable |
| M2 | 2/2 | LIQUIDITY | B | 493 | 2016-07-10 | 9.3 | 0.1563 | 0.1329 | 0.0234 | [0.0002, 0.0626] | clearly worse | 1.433 | 1.042 | - | family B (rule ours) |
| RSI_14 | 2/2 | TECHNICAL | B | 493 | 2016-07-10 | 9.3 | 0.1436 | 0.1329 | 0.0107 | [-0.0106, 0.0446] | tied | 1.392 | 0.979 | - | family B (rule ours) |
| DVOL | 2/2 | VOL | C | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| R1 | 1/1 | REGIME | R | 45 | 2018-11-25 | 0.85 | 0.2764 | 0.0921 | 0.1844 | [0.0531, 0.3057] | clearly worse | 1.890 | 0.529 | - | not decidable |
| R2 | 1/1 | REGIME | R | 45 | 2018-11-25 | 0.85 | 0.1211 | 0.0921 | 0.0290 | [-0.0177, 0.0996] | tied | 1.321 | 1.299 | - | not decidable |
| S2F_463D | 2/2 | S2F | A | 493 | 2016-07-10 | 9.3 | 0.4627 | 0.1329 | 0.3299 | [0.1515, 0.4735] | clearly worse | 2.902 | 2.902 | - | unverified reimplementation (no check) |
| S2FX | 2/2 | S2F | A | 294 | 2020-05-03 | 5.55 | 1.1815 | 0.1118 | 1.0697 | [0.8162, 1.6587] | clearly worse | 15.189 | 15.189 | - | not decidable |
| HALVING_GEOMEAN | 2/2 | CYCLE | A | 372 | 2016-07-10 | 7.02 | 0.6812 | 0.1277 | 0.5535 | [0.3560, 0.6846] | clearly worse | 4.800 | 4.800 | - | not decidable |
| MVRV_EXTREME_BANDS | 3/3 | REALIZED | B | 493 | 2016-07-10 | 9.3 | 0.3532 | 0.1329 | 0.2203 | [0.1156, 0.3528] | clearly worse | 2.255 | 0.999 | - | family B (rule ours) |
| AVG_PRICE | 2/2 | REALIZED | B | 493 | 2016-07-10 | 9.3 | 0.7115 | 0.1329 | 0.5786 | [0.3019, 0.7483] | clearly worse | 5.146 | 0.194 | - | family B (rule ours) |
| INVESTOR_PRICE | 2/2 | REALIZED | B | 493 | 2016-07-10 | 9.3 | 0.4719 | 0.1329 | 0.3390 | [0.2650, 0.4697] | clearly worse | 2.964 | 0.431 | - | family B (rule ours) |
| MA2Y_MULT | 2/2 | MA_LONG | B | 493 | 2016-07-10 | 9.3 | 0.3887 | 0.1329 | 0.2558 | [0.1913, 0.3767] | clearly worse | 2.447 | 0.888 | - | family B (rule ours) |
| AHR999 | 2/2 | AHR999 | B | 493 | 2016-07-10 | 9.3 | 0.1354 | 0.1329 | 0.0025 | [-0.0288, 0.0283] | tied | 1.366 | 1.093 | - | family B (rule ours) |
| PI_CYCLE | 3/3 | MA_CROSS | B | 493 | 2016-07-10 | 9.3 | 0.1368 | 0.1329 | 0.0039 | [-0.0003, 0.0130] | tied | 1.370 | 1.067 | - | family B (rule ours) |
| PI_CYCLE_BOTTOM | 2/2 | MA_CROSS | B | 493 | 2016-07-10 | 9.3 | 0.1350 | 0.1329 | 0.0021 | [-0.0023, 0.0095] | tied | 1.365 | 1.058 | - | family B (rule ours) |
| BPT_BANDS | 2/2 | MA_LONG | B | 492 | 2016-07-17 | 9.28 | 0.1777 | 0.1319 | 0.0458 | [0.0106, 0.0993] | clearly worse | 1.506 | 0.994 | - | family B (rule ours) |
| EUTHYMIA | 1/1 | PL_CAL | A | 493 | 2016-07-10 | 9.3 | 0.2092 | 0.1329 | 0.0763 | [0.0160, 0.1520] | clearly worse | 1.619 | 1.004 | - | counted |
| MACD_12_26_9 | 1/1 | TECHNICAL | B | 493 | 2016-07-10 | 9.3 | 0.1330 | 0.1329 | 0.0001 | [-0.0053, 0.0066] | tied | 1.358 | 1.055 | - | family B (rule ours) |
| BOLLINGER_PB | 1/1 | TECHNICAL | B | 493 | 2016-07-10 | 9.3 | 0.1453 | 0.1329 | 0.0125 | [-0.0091, 0.0356] | tied | 1.397 | 1.007 | - | family B (rule ours) |
| MA_50_200 | 1/1 | TECHNICAL | B | 493 | 2016-07-10 | 9.3 | 0.1427 | 0.1329 | 0.0098 | [0.0026, 0.0187] | clearly worse | 1.389 | 1.065 | - | family B (rule ours) |
| GARCH_11_T | 1/1 | GARCH | A | 493 | 2016-07-10 | 9.3 | 0.2786 | 0.1329 | 0.1457 | [0.0184, 0.2008] | clearly worse | 1.899 | 1.239 | - | unverified reimplementation (check failed) |
| TSMOM | 1/1 | MOMENTUM | A | 493 | 2016-07-10 | 9.3 | 0.3859 | 0.1329 | 0.2530 | [0.0488, 0.3743] | clearly worse | 2.432 | 1.986 | - | unverified reimplementation (no check) |
| NVT_SIGNAL | 1/1 | NVT | B | 493 | 2016-07-10 | 9.3 | 0.1358 | 0.1329 | 0.0029 | [-0.0072, 0.0290] | tied | 1.367 | 1.003 | - | family B (rule ours) |

## 1826 d — shipped B_LINE (W16, 285 origins, score 0.1458) · counted 0 models / 0 kin · reality-check p -

| id | rev | kin | fam | n | start | eff blocks | score | shipped | diff | 90% CI | bin | miss x | bias x | coverage | counted / shown because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SHIPPED_B_LINE | -/- | - | control | 285 | - | - | 0.1458 | - | - | - | - | - | - | - | control row |
| C_LINE | 2/2 | PL_CAL | A | 285 | 2016-07-10 | 1.09 | 0.2317 | 0.1458 | 0.0859 | [0.0816, 0.0881] | clearly worse | 1.705 | 1.376 | - | not decidable |
| B_LINE | 2/2 | PL_BLOCK | A | 285 | 2016-07-10 | 1.09 | 0.1458 | 0.1458 | 0.0000 | [0.0000, 0.0000] | tied | 1.399 | 0.979 | - | not decidable |
| CYCLE_REPEAT | 3/3 | CYCLE | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| PLANC_T1 | 2/2 | PL_QUANT | A | 285 | 2016-07-10 | 1.09 | 0.1966 | 0.1458 | 0.0508 | [0.0508, 0.0508] | clearly worse | 1.573 | 1.175 | - | not decidable |
| PLANC_T3 | 2/2 | PL_QUANT | A | 285 | 2016-07-10 | 1.09 | 0.1571 | 0.1458 | 0.0113 | [0.0113, 0.0113] | clearly worse | 1.436 | 0.813 | - | not decidable |
| PLANC_T4 | 2/2 | PL_DECAY | A | 285 | 2016-07-10 | 1.09 | 0.1752 | 0.1458 | 0.0294 | [0.0294, 0.0418] | clearly worse | 1.497 | 0.711 | - | not decidable |
| PLANC_PERCENTILE | 2/2 | PL_DECAY | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| SANTOSTASI_QUANTILE_GH | 2/2 | PL_QUANT | A | 285 | 2016-07-10 | 1.09 | 0.1966 | 0.1458 | 0.0508 | [0.0508, 0.0508] | clearly worse | 1.573 | 1.175 | - | not decidable |
| SANTOSTASI_PL | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| DACOINMINSTER | 2/2 | PL_CAL | A | 285 | 2016-07-10 | 1.09 | 0.1463 | 0.1458 | 0.0006 | [0.0006, 0.0168] | clearly worse | 1.401 | 0.816 | - | not decidable |
| BURGER_CORRIDOR | 2/2 | PL_CAL | A | 120 | 2019-09-08 | 0.46 | 0.1663 | 0.1538 | 0.0125 | [-0.0289, 0.0104] | tied | 1.467 | 1.467 | - | not decidable |
| LPPL_PERRENOD_M1A | 2/2 | LPPL | A | 285 | 2016-07-10 | 1.09 | 0.1849 | 0.1458 | 0.0392 | [0.0392, 0.0392] | clearly worse | 1.531 | 0.817 | - | not decidable |
| LPPL_PERRENOD_M1C | 2/2 | LPPL | A | 285 | 2016-07-10 | 1.09 | 0.1724 | 0.1458 | 0.0266 | [0.0266, 0.0266] | clearly worse | 1.487 | 0.755 | - | not decidable |
| BAQUERO_ORIGIN_SHIFT | 2/2 | PL_SHIFT | A | 285 | 2016-07-10 | 1.09 | 0.2845 | 0.1458 | 0.1387 | [0.1049, 0.1375] | clearly worse | 1.925 | 1.920 | - | not decidable |
| LOGGROWTH_GENERIC | 2/2 | SIGMOID | A | 285 | 2016-07-10 | 1.09 | 0.6824 | 0.1458 | 0.5366 | [0.5449, 0.5817] | clearly worse | 4.813 | 0.208 | - | not decidable |
| S2F_PLANB | 2/2 | S2F | A | 285 | 2016-07-10 | 1.09 | 0.9376 | 0.1458 | 0.7918 | [0.7548, 0.7820] | clearly worse | 8.661 | 8.661 | - | not decidable |
| S2F_PLANB_FIXED | 2/2 | S2F | A | 144 | 2019-03-24 | 0.55 | 0.8810 | 0.1409 | 0.7401 | [0.7283, 0.7406] | clearly worse | 7.603 | 7.603 | - | not decidable |
| S2I | 4/4 | S2F | A | 285 | 2016-07-10 | 1.09 | 0.7752 | 0.1458 | 0.6294 | [0.6107, 0.6294] | clearly worse | 5.960 | 5.960 | - | not decidable |
| RAINBOW_2014 | 2/2 | PL_CAL | A | 285 | 2016-07-10 | 1.09 | 0.8770 | 0.1458 | 0.7312 | [0.6891, 0.7297] | clearly worse | 7.534 | 7.534 | - | not decidable |
| METCALFE_ADDR | 2/2 | NETWORK | A | 285 | 2016-07-10 | 1.09 | 1.4896 | 0.1458 | 1.3438 | [1.3438, 1.3973] | clearly worse | 30.875 | 0.032 | - | not decidable |
| MONSTER_BITCOIN_COM | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MONSTER_FAIRPRICE | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MULTI_SIGMOID | 2/2 | SIGMOID | A | 285 | 2016-07-10 | 1.09 | 1.0335 | 0.1458 | 0.8878 | [0.8878, 0.9669] | clearly worse | 10.803 | 0.119 | - | not decidable |
| HALVING_ANALOG | 2/2 | CYCLE | A | - | - | - | - | - | - | - | - | - | - | - | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| REALIZED_PRICE | 3/3 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MA200W | 3/3 | MA_LONG | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MA4Y | 3/3 | MA_LONG | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MAYER | 2/2 | MA_SHORT | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| GOLDEN_RATIO | 3/3 | MA_SHORT | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| THERMOCAP | 3/3 | MINER_COST | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| DELTA_CAP | 2/2 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| TOP_CAP | 2/2 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MVRV | 2/2 | MVRV | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MVRV_Z | 3/3 | MVRV | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| PUELL | 3/3 | MINER_COST | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| HASH_RIBBONS | 3/3 | HASHRATE | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| FEAR_GREED | 2/2 | SENTIMENT | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| M2 | 2/2 | LIQUIDITY | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| RSI_14 | 2/2 | TECHNICAL | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| DVOL | 2/2 | VOL | C | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| R1 | 1/1 | REGIME | R | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| R2 | 1/1 | REGIME | R | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| S2F_463D | 2/2 | S2F | A | 285 | 2016-07-10 | 1.09 | 1.0177 | 0.1458 | 0.8720 | [0.8551, 0.8841] | clearly worse | 10.417 | 10.417 | - | not decidable |
| S2FX | 2/2 | S2F | A | 86 | 2020-05-03 | 0.33 | 1.9208 | 0.1663 | 1.7546 | [1.7166, 1.7546] | clearly worse | 83.338 | 83.338 | - | not decidable |
| HALVING_GEOMEAN | 2/2 | CYCLE | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MVRV_EXTREME_BANDS | 3/3 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| AVG_PRICE | 2/2 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| INVESTOR_PRICE | 2/2 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MA2Y_MULT | 2/2 | MA_LONG | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| AHR999 | 2/2 | AHR999 | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| PI_CYCLE | 3/3 | MA_CROSS | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| PI_CYCLE_BOTTOM | 2/2 | MA_CROSS | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| BPT_BANDS | 2/2 | MA_LONG | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| EUTHYMIA | 1/1 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MACD_12_26_9 | 1/1 | TECHNICAL | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| BOLLINGER_PB | 1/1 | TECHNICAL | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MA_50_200 | 1/1 | TECHNICAL | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| GARCH_11_T | 1/1 | GARCH | A | 285 | 2016-07-10 | 1.09 | 0.7086 | 0.1458 | 0.5629 | [0.4499, 0.5576] | clearly worse | 5.113 | 3.739 | - | not decidable |
| TSMOM | 1/1 | MOMENTUM | A | 223 | 2017-09-17 | 0.85 | 1.3191 | 0.1349 | 1.1842 | [1.1835, 1.2076] | clearly worse | 20.850 | 20.223 | - | not decidable |
| NVT_SIGNAL | 1/1 | NVT | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |

## 3652 d — shipped B_LINE (W13, 207 origins, score 0.1726) · counted 0 models / 0 kin · reality-check p -

| id | rev | kin | fam | n | start | eff blocks | score | shipped | diff | 90% CI | bin | miss x | bias x | coverage | counted / shown because |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SHIPPED_B_LINE | -/- | - | control | 207 | - | - | 0.1726 | - | - | - | - | - | - | - | control row |
| C_LINE | 2/2 | PL_CAL | A | 207 | 2013-01-06 | 0.4 | 0.4434 | 0.1726 | 0.2708 | [0.2708, 0.2708] | clearly worse | 2.776 | 2.776 | - | not decidable |
| B_LINE | 2/2 | PL_BLOCK | A | 207 | 2013-01-06 | 0.4 | 0.1726 | 0.1726 | 0.0000 | [0.0000, 0.0000] | tied | 1.488 | 1.342 | - | not decidable |
| CYCLE_REPEAT | 3/3 | CYCLE | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| PLANC_T1 | 2/2 | PL_QUANT | A | 207 | 2013-01-06 | 0.4 | 0.5214 | 0.1726 | 0.3488 | [0.3488, 0.3488] | clearly worse | 3.322 | 3.322 | - | not decidable |
| PLANC_T3 | 2/2 | PL_QUANT | A | 207 | 2013-01-06 | 0.4 | 0.2941 | 0.1726 | 0.1216 | [0.1216, 0.1216] | clearly worse | 1.968 | 1.134 | - | not decidable |
| PLANC_T4 | 2/2 | PL_DECAY | A | 207 | 2013-01-06 | 0.4 | 0.1523 | 0.1726 | -0.0203 | [-0.0203, -0.0203] | lower | 1.420 | 0.707 | - | not decidable |
| PLANC_PERCENTILE | 2/2 | PL_DECAY | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| SANTOSTASI_QUANTILE_GH | 2/2 | PL_QUANT | A | 207 | 2013-01-06 | 0.4 | 0.5214 | 0.1726 | 0.3488 | [0.3488, 0.3488] | clearly worse | 3.322 | 3.322 | - | not decidable |
| SANTOSTASI_PL | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| DACOINMINSTER | 2/2 | PL_CAL | A | 201 | 2013-02-17 | 0.39 | 0.1137 | 0.1645 | -0.0509 | [-0.0509, -0.0509] | lower | 1.299 | 0.847 | - | not decidable |
| BURGER_CORRIDOR | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| LPPL_PERRENOD_M1A | 2/2 | LPPL | A | 207 | 2013-01-06 | 0.4 | 0.0808 | 0.1726 | -0.0918 | [-0.0918, -0.0918] | lower | 1.204 | 1.098 | - | not decidable |
| LPPL_PERRENOD_M1C | 2/2 | LPPL | A | 207 | 2013-01-06 | 0.4 | 0.1728 | 0.1726 | 0.0002 | [0.0002, 0.0002] | clearly worse | 1.489 | 0.943 | - | not decidable |
| BAQUERO_ORIGIN_SHIFT | 2/2 | PL_SHIFT | A | 207 | 2013-01-06 | 0.4 | 0.8452 | 0.1726 | 0.6726 | [0.6726, 0.6726] | clearly worse | 7.002 | 7.002 | - | not decidable |
| LOGGROWTH_GENERIC | 2/2 | SIGMOID | A | 207 | 2013-01-06 | 0.4 | 1.9756 | 0.1726 | 1.8030 | [1.8030, 1.8030] | clearly worse | 94.528 | 0.013 | - | not decidable |
| S2F_PLANB | 2/2 | S2F | A | 207 | 2013-01-06 | 0.4 | 2.1218 | 0.1726 | 1.9492 | [1.9492, 1.9492] | clearly worse | 132.363 | 132.363 | - | not decidable |
| S2F_PLANB_FIXED | 2/2 | S2F | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| S2I | 4/4 | S2F | A | 207 | 2013-01-06 | 0.4 | 2.0621 | 0.1726 | 1.8895 | [1.8895, 1.8895] | clearly worse | 115.373 | 115.373 | - | not decidable |
| RAINBOW_2014 | 2/2 | PL_CAL | A | 114 | 2014-10-19 | 0.22 | 0.9014 | 0.1061 | 0.7953 | [0.7953, 0.7953] | clearly worse | 7.969 | 7.969 | - | not decidable |
| METCALFE_ADDR | 2/2 | NETWORK | A | 207 | 2013-01-06 | 0.4 | 2.4237 | 0.1726 | 2.2512 | [2.2512, 2.2512] | clearly worse | 265.297 | 0.004 | - | not decidable |
| MONSTER_BITCOIN_COM | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MONSTER_FAIRPRICE | 2/2 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MULTI_SIGMOID | 2/2 | SIGMOID | A | 207 | 2013-01-06 | 0.4 | 2.2835 | 0.1726 | 2.1109 | [2.1109, 2.1109] | clearly worse | 192.092 | 0.005 | - | not decidable |
| HALVING_ANALOG | 2/2 | CYCLE | A | - | - | - | - | - | - | - | - | - | - | - | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| REALIZED_PRICE | 3/3 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MA200W | 3/3 | MA_LONG | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MA4Y | 3/3 | MA_LONG | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MAYER | 2/2 | MA_SHORT | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| GOLDEN_RATIO | 3/3 | MA_SHORT | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| THERMOCAP | 3/3 | MINER_COST | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| DELTA_CAP | 2/2 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| TOP_CAP | 2/2 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MVRV | 2/2 | MVRV | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MVRV_Z | 3/3 | MVRV | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| PUELL | 3/3 | MINER_COST | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| HASH_RIBBONS | 3/3 | HASHRATE | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| FEAR_GREED | 2/2 | SENTIMENT | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| M2 | 2/2 | LIQUIDITY | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| RSI_14 | 2/2 | TECHNICAL | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| DVOL | 2/2 | VOL | C | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| R1 | 1/1 | REGIME | R | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| R2 | 1/1 | REGIME | R | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| S2F_463D | 2/2 | S2F | A | 207 | 2013-01-06 | 0.4 | 2.3778 | 0.1726 | 2.2052 | [2.2052, 2.2052] | clearly worse | 238.656 | 238.656 | - | not decidable |
| S2FX | 2/2 | S2F | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| HALVING_GEOMEAN | 2/2 | CYCLE | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MVRV_EXTREME_BANDS | 3/3 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| AVG_PRICE | 2/2 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| INVESTOR_PRICE | 2/2 | REALIZED | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MA2Y_MULT | 2/2 | MA_LONG | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| AHR999 | 2/2 | AHR999 | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| PI_CYCLE | 3/3 | MA_CROSS | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| PI_CYCLE_BOTTOM | 2/2 | MA_CROSS | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| BPT_BANDS | 2/2 | MA_LONG | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| EUTHYMIA | 1/1 | PL_CAL | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| MACD_12_26_9 | 1/1 | TECHNICAL | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| BOLLINGER_PB | 1/1 | TECHNICAL | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| MA_50_200 | 1/1 | TECHNICAL | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |
| GARCH_11_T | 1/1 | GARCH | A | 207 | 2013-01-06 | 0.4 | 0.4817 | 0.1726 | 0.3091 | [0.3091, 0.3091] | clearly worse | 3.032 | 1.866 | - | not decidable |
| TSMOM | 1/1 | MOMENTUM | A | 0 | None | 0.0 | - | - | - | - | None | - | - | - | no scoreable origins |
| NVT_SIGNAL | 1/1 | NVT | B | - | - | - | - | - | - | - | - | - | - | - | not defined at this length |

## Registry (batches 1-4)

A-fixed rows forecast with the author's published coefficients; their check column is a data-match diagnostic (does our data give the author's fit?), not a test of the reimplementation.

| id | batch | family / rule | kin | ours | published | check value | check | look-ahead | status |
|---|---|---|---|---|---|---|---|---|---|
| C_LINE | 1 | A / A-wf | PL_CAL | 7 | 2026-12-21 | 5.68515 | pass | 0.000 | implemented |
| B_LINE | 1 | A / A-wf | PL_BLOCK | 180,365,1826,3652 | 2026-12-21 | - | - | 0.000 | implemented |
| CYCLE_REPEAT | 1 | A / A-wf | CYCLE | 180,365 | 2026-12-21 | - | - | 0.000 | implemented |
| PLANC_T1 | 1 | A / A-wf | PL_QUANT | - | 2026-12-21 | - | - | 0.000 | implemented |
| PLANC_T3 | 1 | A / A-wf | PL_QUANT | - | 2026-12-21 | - | - | 0.000 | implemented |
| PLANC_T4 | 1 | A / A-wf | PL_DECAY | - | 2026-12-21 | - | - | 0.000 | implemented |
| PLANC_PERCENTILE | 1 | A / A-fixed | PL_DECAY | - | 2026-11-28 | 99072.9 | pass (data-match) | 0.000 | implemented |
| SANTOSTASI_QUANTILE_GH | 1 | A / A-wf | PL_QUANT | - | 2026-12-21 | - | - | 0.000 | implemented |
| SANTOSTASI_PL | 1 | A / A-fixed | PL_CAL | - | 2024-02-02 | 5.69263 | pass (data-match) | 0.000 | implemented |
| DACOINMINSTER | 1 | A / A-fixed | PL_CAL | - | 2013-02-13 | 5.48481 | FAIL (data-match) | 0.000 | implemented |
| BURGER_CORRIDOR | 1 | A / A-fixed | PL_CAL | - | 2019-09-04 | 5.82244 | pass (data-match) | 0.000 | implemented |
| LPPL_PERRENOD_M1A | 1 | A / A-wf | LPPL | - | 2026-12-21 | 2.05237 | pass | 0.000 | implemented |
| LPPL_PERRENOD_M1C | 1 | A / A-wf | LPPL | - | 2026-12-21 | 2.07242 | pass | 0.000 | implemented |
| BAQUERO_ORIGIN_SHIFT | 1 | A / A-wf | PL_SHIFT | - | 2026-12-21 | 6.33604 | pass | 0.000 | implemented |
| LOGGROWTH_GENERIC | 1 | A / A-wf | SIGMOID | - | 2026-12-21 | 0.957034 | FAIL | 0.000 | implemented |
| S2F_PLANB | 1 | A / A-wf | S2F | - | 2026-12-21 | 3.67458 | FAIL | 0.000 | implemented |
| S2F_PLANB_FIXED | 1 | A / A-fixed | S2F | - | 2019-03-22 | 3.67458 | FAIL (data-match) | 0.000 | implemented |
| S2I | 1 | A / A-wf | S2F | - | 2026-12-21 | - | - | 0.000 | implemented |
| RAINBOW_2014 | 1 | A / A-fixed | PL_CAL | - | 2014-10-14 | 2017-11-22 | pass (data-match) | 0.000 | implemented |
| METCALFE_ADDR | 1 | A / A-wf | NETWORK | - | 2026-12-21 | - | - | 0.000 | implemented |
| MONSTER_BITCOIN_COM | 1 | A / A-fixed | PL_CAL | - | 2026-11-28 | - | - | 0.000 | implemented |
| MONSTER_FAIRPRICE | 1 | A / A-fixed | PL_CAL | - | 2026-11-28 | - | - | 0.000 | implemented |
| MULTI_SIGMOID | 1 | A / A-wf | SIGMOID | - | 2026-12-21 | 0.975573 | pass | 0.000 | implemented |
| HALVING_ANALOG | 1 | A / A-wf | CYCLE | 180,365 | 2026-12-21 | - | - | 0.000 | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| REALIZED_PRICE | 1 | B / B-anchor | REALIZED | - | 2026-12-21 | - | - | 0.000 | implemented |
| MA200W | 1 | B / B-anchor | MA_LONG | - | 2026-12-21 | - | - | 0.000 | implemented |
| MA4Y | 1 | B / B-anchor | MA_LONG | - | 2026-12-21 | - | - | 0.000 | implemented |
| MAYER | 1 | B / B-anchor | MA_SHORT | - | 2026-12-21 | - | - | 0.000 | implemented |
| GOLDEN_RATIO | 1 | B / B-anchor | MA_SHORT | - | 2026-12-21 | - | - | 0.000 | implemented |
| THERMOCAP | 1 | B / B-anchor | MINER_COST | - | 2026-12-21 | - | - | 0.000 | implemented |
| DELTA_CAP | 1 | B / B-anchor | REALIZED | - | 2026-12-21 | - | - | 0.000 | implemented |
| TOP_CAP | 1 | B / B-anchor | REALIZED | - | 2026-12-21 | - | - | 0.000 | implemented |
| MVRV | 1 | B / B-signal | MVRV | - | 2026-12-21 | - | - | 0.000 | implemented |
| MVRV_Z | 1 | B / B-signal | MVRV | - | 2026-12-21 | - | - | 0.000 | implemented |
| PUELL | 1 | B / B-signal | MINER_COST | - | 2026-12-21 | - | - | 0.000 | implemented |
| HASH_RIBBONS | 1 | B / B-signal | HASHRATE | - | 2026-12-21 | - | - | 0.000 | implemented |
| FEAR_GREED | 1 | B / B-signal | SENTIMENT | - | 2026-12-21 | - | - | 0.000 | implemented |
| M2 | 1 | B / B-signal | LIQUIDITY | - | 2026-12-21 | - | - | 0.000 | implemented |
| RSI_14 | 1 | B / B-signal | TECHNICAL | - | 2026-12-21 | - | - | 0.000 | implemented |
| DVOL | 1 | C / C | VOL | - | 2026-12-21 | - | - | 0.000 | implemented |
| R1 | 1 | R / R | REGIME | - | 2026-12-21 | - | - | 0.000 | implemented |
| R2 | 1 | R / R | REGIME | - | 2026-12-21 | - | - | 0.000 | implemented |
| S2F_463D | 2 | A / A-wf | S2F | - | 2026-12-21 | - | - | 0.000 | implemented |
| S2FX | 2 | A / A-fixed | S2F | - | 2020-04-27 | - | - | 0.000 | implemented |
| HALVING_GEOMEAN | 2 | A / A-wf | CYCLE | - | 2026-12-21 | - | - | 0.000 | implemented |
| MVRV_EXTREME_BANDS | 2 | B / B-anchor | REALIZED | - | 2026-12-21 | - | - | 0.000 | implemented |
| AVG_PRICE | 2 | B / B-anchor | REALIZED | - | 2026-12-21 | - | - | 0.000 | implemented |
| INVESTOR_PRICE | 2 | B / B-anchor | REALIZED | - | 2026-12-21 | - | - | 0.000 | implemented |
| MA2Y_MULT | 2 | B / B-anchor | MA_LONG | - | 2026-12-21 | - | - | 0.000 | implemented |
| AHR999 | 2 | B / B-signal | AHR999 | - | 2026-12-21 | - | - | 0.000 | implemented |
| PI_CYCLE | 2 | B / B-signal | MA_CROSS | - | 2026-12-21 | - | - | 0.000 | implemented |
| PI_CYCLE_BOTTOM | 2 | B / B-signal | MA_CROSS | - | 2026-12-21 | - | - | 0.000 | implemented |
| BPT_BANDS | 2 | B / B-signal | MA_LONG | - | 2026-12-21 | - | - | 0.000 | implemented |
| EUTHYMIA | 3 | A / A-wf | PL_CAL | - | 2026-10-25 | 226688 | pass | 0.000 | implemented |
| MACD_12_26_9 | 3 | B / B-signal | TECHNICAL | - | 2026-12-21 | - | - | 0.000 | implemented |
| BOLLINGER_PB | 3 | B / B-signal | TECHNICAL | - | 2026-12-21 | - | - | 0.000 | implemented |
| MA_50_200 | 3 | B / B-signal | TECHNICAL | - | 2026-12-21 | - | - | 0.000 | implemented |
| GARCH_11_T | 4 | A / A-wf | GARCH | - | 2026-12-23 | 0.864743 | FAIL | 0.000 | implemented |
| TSMOM | 4 | A / A-wf | MOMENTUM | - | 2026-12-23 | - | - | 0.000 | implemented |
| NVT_SIGNAL | 4 | B / B-signal | NVT | - | 2026-12-23 | - | - | 0.000 | implemented |

## Listed but untestable on free data (68; part of the page denominator)

| id | name | reason |
|---|---|---|
| STH_LTH_REALIZED | Short- and long-term-holder realized price | needs coin ages (UTXO age), not in the free data |
| ACTIVE_PRICE | Active price (realized price / liveliness) | needs coin-days destroyed (liveliness), not in the free data |
| TRUE_MARKET_MEAN | True market mean price | needs liveliness (coin-days destroyed), not in the free data |
| VAULTED_PRICE | Vaulted price | needs coinblocks (vaultedness), not in the free data |
| COINTIME_PRICE | Cointime price | needs coinblocks stored and destroyed, not in the free data |
| HAYES_COSTPROD | Cost-of-production model (Hayes) | needs electricity price and hardware efficiency histories; only assumed values exist, not free data |
| S2F_VECM | Cointegration / error-correction stock-to-flow | a test method; lag order and sampling frequency are not stated, so the formula is incomplete |
| FIDELITY_DEMAND | Demand model (Metcalfe + adoption S-curve) | coefficients a, b, c not published; non-zero address counts not in the free data |
| EQ_OF_EXCHANGE | Equation-of-exchange valuation (MV = PQ) | needs adjusted transfer volume (paid data) and an assumed velocity |
| PAGNOTTA_BURASCHI | Equilibrium valuation of decentralized networks | structural parameters need a calibration that is not published |
| LOUKAS_4Y | Four-year cycle timing (Loukas) | timing windows only; no price rule |
| PLANB_FLOOR_2021 | Floor model (2021) | one dated call (family D); the rule is not public |
| FINNEY_WEALTH | World-wealth valuation (Finney) | undated thought experiment (family D) |
| JPM_GOLD_PARITY | Volatility-adjusted gold parity | needs private gold holdings and gold volatility histories, not in the free data |
| VANECK_2050 | 2050 valuation scenarios | dated 2050 scenarios (family D), unresolved |
| PREDICTION_MKTS | Prediction-market implied distributions | contract price histories are not in the free data |
| BITBO_ADV_CYCLE_REPEAT | Advanced Cycle Repeat | formula not published |
| PLANC_LOWS5 | Power Law of Lows (five cycle lows, block height and calendar) | fitted to the cycle lows themselves; only three later lows (2018, 2022, 2026) to test on, too few for a test |
| BTCPL_FLOOR | The Floor (power-law floor) | a floor rather than a forecast, and its published constants were fitted with data after the dates they would forecast |
| SMINSTON_DECAY | Decay Channel | exact constants are behind a paywall |
| TV_COMPRESS_CHANNEL | Compressing Power Law Channel | defines only the channel width, with hand-set parameters |
| TV_CYCLE_ANCHORS | Cycle Anchors power-law channel | anchored to cycle tops and bottoms that are known only afterwards (uses future data) |
| LPPLS_SORNETTE | Generalized Metcalfe's law + LPPLS bubble model | fit windows and the Metcalfe component are not stated; the plain LPPL form is registered as LPPL_PERRENOD_M1A / M1C |
| LPPLS_SHU | LPPLS confidence indicator | a bubble-warning indicator, not a price forecast |
| NVPL | Naive-power-law blend | blend weights not published |
| MOLNAR_CLOCK | Bitcoin Runs on a Clock | a timing rule for cycle peaks and lows, not a price level; three cycles to test on |
| LINGERIE | Lingerie Model | published coefficients were fitted with later data; a refit would no longer be the author's model |
| XAVION_HALVING | Halving Cycle Analyzer | its settings were chosen on altcoin prices, which are not in the free data |
| ROMERO_HARMONIC | Harmonic Time Model | the full formula is only in a whitepaper PDF and has not been transcribed here |
| GANTZ_GBQ | Gradient-boosting quantile model | published only as code; this harness rebuilds models from stated formulas and never runs outside code |
| GABREMOKU_ANALOG | Statistical Forecaster + power law | published only as TradingView Pine code, with no stated formula |
| KARTHICK_TIMEXER | TimeXer with global M2 | a deep network evaluated on one train/test split; global M2 is not in the free data |
| LIEFSUN_MSVAR | Markov-switching VAR | a regime model, not a price-level forecast |
| BAYES_TS | Bayesian structural time series, ridge, LASSO, gradient boosting and random forest (18 specifications) | the specifications are not published |
| LOGGROWTH_DTW | Logarithmic Growth Curve | no equation published |
| COWEN_BANDS | Log-regression bands (top = prior top minus 2.5 bands) | band rule not fully specified |
| COWEN_RISK | Risk Metric | formula not public |
| RAINBOW_V2_DYN | Rainbow chart v2 (dynamic power-law regression since 2012) | coefficients not published; the form is a calendar power law, as C_LINE |
| HPR_RAINBOW | Halving Price Regression rainbow | fitted through the third halving (2020-05-11), so only later forecast dates are out of sample, too few to score |
| BITBO_REALIZED_PROJ | Realized Price Projection | needs a 10-year moving average (forecast dates from 2019 only) and the lower band is not stated |
| CVDD | CVDD (Cumulative Value Days Destroyed) floor | needs coin-days destroyed, not in the free data |
| TERMINAL_PRICE | Terminal Price | needs coin-days destroyed, not in the free data |
| BALANCED_PRICE | Balanced Price | needs coin-days destroyed, not in the free data |
| PI_CYCLE_PRED | Pi Cycle Top Prediction (cross-date extrapolation) | extrapolation rule not published; about four past events |
| CAPRIOLE_MACRO | Bitcoin Macro Index | inputs are mostly paid data |
| PETERSON_METCALFE | Metcalfe's law with Gompertz adoption | Gompertz parameters not public; account counts not in the free data |
| PETERSON_LPF | Lowest Price Forward | the floor is the minimum of FUTURE prices, so it is not a forecast |
| NVT_PRICE | NVT / NVT signal price | needs adjusted on-chain transaction volume (paid data); free proxies differ, and one is tested as NVT_SIGNAL |
| HODL_ROOT | Rational Root HODL model | needs supply by coin age (paid data) |
| EDWARDS_ENERGY | Energy Value | needs mining-hardware efficiency (joules per hash), not in the free data |
| EDWARDS_PRODCOST | Production (electrical) cost floor | needs electricity-cost and hardware inputs that are not in the free data |
| BEAM | BEAM (Bitcoin Economics Adaptive Multiple) | averaging window not published |
| CYCLE_LOW_MULT | Cycle Low Multiple | three cycles only |
| ETF_FLOWS | ETF flows and holdings | history starts 2024-01-11, too short to test |
| FUTURES_BASIS | Futures basis and funding rates | futures basis and funding histories are not in the free data |
| OPTIONS_DENSITY | Option-implied price density | option-chain histories are not in the free data |
| STANCHART | Standard Chartered: $200k by end-2025 | one dated call (family D) |
| BITWISE | Bitwise: $200k in 2025 | one dated call (family D) |
| VANECK | VanEck: $180k by end-2025 | one dated call (family D) |
| ARK_2030 | ARK Big Ideas: $1.36M by 2030 | one dated 2030 call (family D), unresolved |
| WOO_CALLS | Woo: $200k by Dec 2021; $12k by Nov 2022 | dated calls (family D) |
| TIMMER_CHANNEL | Power-law channel ($300k by 2029) | no dated public source found for the channel or its call |
| SANTOSTASI_CALL | Santostasi February 2024 dated peak and trough | dated calls (family D); the power law itself is registered as SANTOSTASI_PL |
| MONSTER_BITCOIN24 | Bitcoin24 growth-rate schedule | a growth-rate schedule, not a fitted model with a stated formula |
| MONSTER_COMPOSITE | Composite scenario builder | a scenario builder, not a fitted model |
| DIFF_REGRESSION | Difficulty Regression price | constants not public; the stated form is unconfirmed |
| SUPPLY_PROFIT | Supply in profit (%) | needs each coin's last-moved price (UTXO-level data); Coin Metrics community data has no such series (its free btc catalog, read 2026-12-21, lists 31 metrics and none for profit, SOPR or coin age; PriceUSD and CapMVRVCur are listed); the free sources found in the first search serve only the last four years or stopped updating on 2026-01-06 |
| LTH_SOPR | Long-term-holder SOPR | needs the age and creation price of every spent output (coin ages, UTXO-level data); Coin Metrics community data has no such series (its free btc catalog, read 2026-12-21, lists 31 metrics and none for profit, SOPR or coin age; PriceUSD and CapMVRVCur are listed); the free full-history source found in the first search stopped updating on 2026-01-06 |

## Found again, already judged untestable in the first search (16; counted there, not again)

| id | reason |
|---|---|
| CVDD | needs coin-days destroyed, not in the free data |
| BALANCED_PRICE | needs coin-days destroyed, not in the free data |
| TERMINAL_PRICE | needs coin-days destroyed, not in the free data |
| NVT_PRICE | needs adjusted on-chain transaction volume (paid data); free proxies differ, and one is tested as NVT_SIGNAL |
| DIFF_REGRESSION | constants not public; the stated form is unconfirmed |
| EDWARDS_PRODCOST | needs electricity-cost and hardware inputs that are not in the free data |
| EDWARDS_ENERGY | needs mining-hardware efficiency (joules per hash), not in the free data |
| RAINBOW_V2_DYN | coefficients not published; the form is a calendar power law, as C_LINE |
| LOGGROWTH_DTW | no equation published |
| COWEN_BANDS | band rule not fully specified |
| PETERSON_LPF | the floor is the minimum of FUTURE prices, so it is not a forecast |
| PETERSON_METCALFE | Gompertz parameters not public; account counts not in the free data |
| LPPLS_SORNETTE | fit windows and the Metcalfe component are not stated; the plain LPPL form is registered as LPPL_PERRENOD_M1A / M1C |
| ARK_2030 | one dated 2030 call (family D), unresolved |
| OPTIONS_DENSITY | option-chain histories are not in the free data |
| FUTURES_BASIS | futures basis and funding histories are not in the free data |

## Found again, the same as a registered entry (24; no new registration)

| name found | registered entry | note |
|---|---|---|
| REALIZED_PRICE | REALIZED_PRICE | same anchor |
| MVRV_BAND | MVRV, R1, R2 | MVRV < 1 and high-MVRV thresholds: the same series as the log-MVRV signal and the two regime rules |
| MVRV_Z | MVRV_Z | same signal |
| THERMOCAP | THERMOCAP | same anchor (the bands are constant multiples) |
| DELTA_CAP | DELTA_CAP | same anchor (the 7x top is a constant multiple) |
| TOP_CAP | TOP_CAP | same anchor; its average-cap component is registered as AVG_PRICE |
| PUELL | PUELL | same signal |
| RAINBOW_2014 | RAINBOW_2014 | same coefficients and origin |
| BURGER_CORRIDOR | BURGER_CORRIDOR | same coefficients |
| SANTOSTASI_PL | SANTOSTASI_PL | same model |
| B_LINE | B_LINE | same block-height power law |
| SANTOSTASI_QUANTILE_GH / PLANC_T1 | SANTOSTASI_QUANTILE_GH, PLANC_T1 | same quantile regression |
| S2F_PLANB | S2F_PLANB, S2F_PLANB_FIXED | same coefficients (3.3, 14.6) |
| S2FX | S2FX | registered in batch 2 from coefficients given by a secondary description (source_verified=False) |
| METCALFE_ADDR | METCALFE_ADDR | same idea (value ~ active addresses squared) |
| MA200W | MA200W | same anchor |
| MAYER | MAYER | same anchor (bands are constant multiples) |
| PI_CYCLE | PI_CYCLE | registered in batch 2 (signal form) |
| GOLDEN_RATIO | GOLDEN_RATIO | same anchor (bands are constant multiples) |
| CYCLE_REPEAT / HALVING_ANALOG | CYCLE_REPEAT, HALVING_GEOMEAN | the halving-anchored geometric-mean path is registered in batch 2 as HALVING_GEOMEAN |
| M2_TILT | M2 | US M2 only; global M2 is not in the free data |
| DVOL | DVOL | same rule |
| BITBO_PL_RAINBOW | C_LINE | first search: Bitbo's long-term power law (support and resistance from a log-log regression of price) is the calendar power law registered as C_LINE |
| MVRV_REG | MVRV | first search: an idea raised in this project's own review (h-day return regressed on log MVRV), not a published model; § 5 tests a signal with the B-signal rule, and log MVRV under that rule is the registered MVRV entry |

## What other models say for 2046-12-19 (7305 days after the data end; report-only, never scored)

report-only: no model is tested at 20 years; A-fixed rows use the published coefficients, A-wf rows the fit to the data end.

| id | rule | kin | price (USD) | note |
|---|---|---|---|---|
| METCALFE_ADDR | A-wf | NETWORK | 6,554 |  |
| MULTI_SIGMOID | A-wf | SIGMOID | 78,004 |  |
| LOGGROWTH_GENERIC | A-wf | SIGMOID | 187,399 |  |
| PLANC_PERCENTILE | A-fixed | PL_DECAY | 4,716,425 |  |
| PLANC_T4 | A-wf | PL_DECAY | 6,107,460 |  |
| DACOINMINSTER | A-fixed | PL_CAL | 6,790,163 |  |
| B_LINE (ours at 5-10 y) | A-wf | PL_BLOCK | 7,074,770 |  |
| PLANC_T3 | A-wf | PL_QUANT | 7,478,667 |  |
| MONSTER_FAIRPRICE | A-fixed | PL_CAL | 9,164,346 |  |
| C_LINE | A-wf | PL_CAL | 9,953,512 |  |
| MONSTER_BITCOIN_COM | A-fixed | PL_CAL | 10,174,199 |  |
| SANTOSTASI_PL | A-fixed | PL_CAL | 10,542,742 |  |
| PLANC_T1 | A-wf | PL_QUANT | 11,006,223 |  |
| SANTOSTASI_QUANTILE_GH | A-wf | PL_QUANT | 11,006,223 |  |
| LPPL_PERRENOD_M1C | A-wf | LPPL | 11,370,803 |  |
| LPPL_PERRENOD_M1A | A-wf | LPPL | 11,893,554 |  |
| BURGER_CORRIDOR | A-fixed | PL_CAL | 15,624,056 |  |
| BAQUERO_ORIGIN_SHIFT | A-wf | PL_SHIFT | 16,190,215 |  |
| RAINBOW_2014 | A-fixed | PL_CAL | 167,950,038 |  |
| S2I | A-wf | S2F | 8,308,976,090 |  |
| S2F_PLANB | A-wf | S2F | 11,341,011,907 |  |
| S2F_463D | A-wf | S2F | 13,457,293,983 |  |
| S2F_PLANB_FIXED | A-fixed | S2F | 86,364,729,593 |  |
| S2FX | A-fixed | S2F | 12,203,861,428,644 |  |
| CYCLE_REPEAT | A-wf | CYCLE | - | no value at 20 years |
| HALVING_ANALOG | A-wf | CYCLE | - | not implementable: the entry bundles five different rules (asymmetric damping, vol-scaled echo, conformal bands, realized-price harmonic, L1 power law + addresses) with no single stated formula |
| HALVING_GEOMEAN | A-wf | CYCLE | - | no value at 20 years |
| EUTHYMIA | A-wf | PL_CAL | - | no value at 20 years |
| GARCH_11_T | A-wf | GARCH | - | no value at 20 years |
| TSMOM | A-wf | MOMENTUM | - | no value at 20 years |

## Realized-price bears (days with MVRV < 1; spells < 120 days apart joined)

| first | last | days | spells | 18th day | x after 90 d | 180 d | 365 d |
|---|---|---|---|---|---|---|---|
| 2011-09-09 | 2012-04-08 | 152 | 11+102+1+9+9+6+11+1+2 | 2011-09-27 | 0.81 | 0.93 | 2.51 |
| 2014-10-04 | 2015-10-22 | 304 | 4+1+5+3+1+2+4+191+9+84 | 2014-12-28 | 0.80 | 0.77 | 1.33 |
| 2018-11-19 | 2019-04-01 | 134 | 134 | 2018-12-06 | 1.10 | 2.18 | 2.15 |
| 2020-03-12 | 2020-03-18 | 6 | 1+5 | - | - | - | - |
| 2022-06-13 | 2023-01-12 | 179 | 35+2+22+52+68 | 2022-06-30 | 1.01 | 0.86 | 1.58 |
| 2026-12-04 | 2026-12-19 | 16 | 16 | - | - | - | - |

## R2 forward forecasts from the data end (checked when they mature)

| origin | h | target | regime | low | point | high |
|---|---|---|---|---|---|---|
| 2026-12-19 | 1 | 2026-12-20 | MVRV<1 (R2 active) | 45426 | 47097 | 49145 |
| 2026-12-19 | 7 | 2026-12-26 | MVRV<1 (R2 active) | 42559 | 47643 | 53174 |
| 2026-12-19 | 30 | 2027-01-18 | MVRV<1 (R2 active) | 38556 | 48973 | 63489 |
| 2026-12-19 | 90 | 2027-03-19 | MVRV<1 (R2 active) | 40021 | 54032 | 91438 |
| 2026-12-19 | 180 | 2027-06-17 | MVRV<1 (R2 active) | 41194 | 75239 | 124966 |
| 2026-12-19 | 365 | 2027-12-19 | MVRV<1 (R2 active) | 65844 | 104831 | 198465 |

## Page counts (PROTOCOL § 7.3; written by page_counts.py)

Headline: 1 year: 6 tested models (4 distinct ideas) count here. 6 (4 ideas) scored clearly worse than ours, 0 tied (none), 0 scored lower (none). Parts of ours, shown separately: B_LINE (tied), CYCLE_REPEAT (clearly worse). Of 128 listed: 55 scored, 68 untestable (reasons: zoo/untestable.json).

| h | shipped | score | eff blocks | status | reality-check p | count-eligible (kin) | clearly worse: models (kin) | tied | lower (named) | parts of ours | listed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | RW_VOL | 0.0587 | 41.92 | decidable (≥ 8 effective blocks) | 0.778 | 7 (5) | 5 (4) | - | DVOL, EUTHYMIA | - | of 128 listed: 59 scored, 68 untestable (reasons: zoo/untestable.json) |
| 180 | B_ENS | 0.1185 | 20.0 | decidable (≥ 8 effective blocks) | 0.998 | 6 (4) | 6 (4) | - | - | B_LINE (clearly worse), CYCLE_REPEAT (clearly worse) | of 128 listed: 55 scored, 68 untestable (reasons: zoo/untestable.json) |
| 1826 | B_LINE | 0.1458 | 1.09 | shown, never decided (§ 7.2: too few independent outcomes) | - | 5 (4) | 5 (4) | - | - | B_LINE (tied) | of 128 listed: 22 scored, 68 untestable (reasons: zoo/untestable.json) |
| 30 | RW_VOL | 0.3827 | 41.62 | decidable (≥ 8 effective blocks) | 0.675 | 7 (5) | 5 (4) | - | DVOL, EUTHYMIA | - | of 128 listed: 56 scored, 68 untestable (reasons: zoo/untestable.json) |
| 365 | B_ENS | 0.1329 | 9.3 | decidable (≥ 8 effective blocks) | 1.000 | 6 (4) | 6 (4) | - | - | B_LINE (tied), CYCLE_REPEAT (clearly worse) | of 128 listed: 55 scored, 68 untestable (reasons: zoo/untestable.json) |
| 3652 | B_LINE | 0.1726 | 0.4 | shown, never decided (§ 7.2: too few independent outcomes) | - | 5 (4) | 4 (4) | - | LPPL_PERRENOD_M1A | B_LINE (tied) | of 128 listed: 18 scored, 68 untestable (reasons: zoo/untestable.json) |
| 7 | PULL_VOL | 0.1480 | 41.85 | decidable (≥ 8 effective blocks) | 0.827 | 6 (5) | 5 (4) | - | DVOL | C_LINE (clearly worse) | of 128 listed: 59 scored, 68 untestable (reasons: zoo/untestable.json) |
| 90 | RW_VOL | 0.7717 | 20.5 | decidable (≥ 8 effective blocks) | 0.549 | 7 (5) | 5 (4) | - | DVOL, EUTHYMIA | - | of 128 listed: 56 scored, 68 untestable (reasons: zoo/untestable.json) |

### Lower than shipped (named in the case box)

| h | id | kin | score | shipped | diff | 90% CI | n | start | decidable |
|---|---|---|---|---|---|---|---|---|---|
| 1 | DVOL | VOL | 0.0494 | 0.0518 | -0.0024 | [-0.0049, 0.0000] | 259 | 2022-01-02 | True |
| 1 | EUTHYMIA | PL_CAL | 0.0586 | 0.0587 | -0.0001 | [-0.0004, 0.0001] | 545 | 2016-07-10 | True |
| 30 | DVOL | VOL | 0.2571 | 0.3006 | -0.0434 | [-0.0702, -0.0124] | 255 | 2022-01-02 | True |
| 30 | EUTHYMIA | PL_CAL | 0.3724 | 0.3827 | -0.0103 | [-0.0190, -0.0013] | 541 | 2016-07-10 | True |
| 3652 | LPPL_PERRENOD_M1A | LPPL | 0.0808 | 0.1726 | -0.0918 | [-0.0918, -0.0918] | 207 | 2013-01-06 | False |
| 7 | DVOL | VOL | 0.1156 | 0.1171 | -0.0015 | [-0.0046, 0.0030] | 258 | 2022-01-02 | True |
| 90 | DVOL | VOL | 0.4436 | 0.5526 | -0.1091 | [-0.1997, -0.0138] | 247 | 2022-01-02 | True |
| 90 | EUTHYMIA | PL_CAL | 0.7356 | 0.7717 | -0.0361 | [-0.0831, 0.0078] | 533 | 2016-07-10 | True |

### Shown only (never counted)

| h | id | rule | bin | shown only because |
|---|---|---|---|---|
| 1 | B_LINE | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | CYCLE_REPEAT | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | PLANC_T1 | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | PLANC_T3 | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | PLANC_T4 | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | PLANC_PERCENTILE | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1 | SANTOSTASI_QUANTILE_GH | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | SANTOSTASI_PL | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1 | DACOINMINSTER | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1 | BURGER_CORRIDOR | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1 | LOGGROWTH_GENERIC | A-wf | clearly worse | unverified reimplementation (check failed) |
| 1 | S2F_PLANB | A-wf | clearly worse | unverified reimplementation (check failed) |
| 1 | S2F_PLANB_FIXED | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1 | S2I | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | RAINBOW_2014 | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1 | METCALFE_ADDR | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | MONSTER_BITCOIN_COM | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1 | MONSTER_FAIRPRICE | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1 | REALIZED_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 1 | MA200W | B-anchor | clearly worse | family B (rule ours) |
| 1 | MA4Y | B-anchor | clearly worse | family B (rule ours) |
| 1 | MAYER | B-anchor | clearly worse | family B (rule ours) |
| 1 | GOLDEN_RATIO | B-anchor | clearly worse | family B (rule ours) |
| 1 | THERMOCAP | B-anchor | clearly worse | family B (rule ours) |
| 1 | DELTA_CAP | B-anchor | clearly worse | family B (rule ours) |
| 1 | TOP_CAP | B-anchor | clearly worse | family B (rule ours) |
| 1 | MVRV | B-signal | tied | family B (rule ours) |
| 1 | MVRV_Z | B-signal | tied | family B (rule ours) |
| 1 | PUELL | B-signal | lower | family B (rule ours) |
| 1 | HASH_RIBBONS | B-signal | lower | family B (rule ours) |
| 1 | FEAR_GREED | B-signal | lower | family B (rule ours) |
| 1 | M2 | B-signal | tied | family B (rule ours) |
| 1 | RSI_14 | B-signal | tied | family B (rule ours) |
| 1 | R1 | R | lower | family R (report-only) |
| 1 | R2 | R | clearly worse | family R (report-only) |
| 1 | S2F_463D | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | S2FX | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1 | HALVING_GEOMEAN | A-wf | clearly worse | unverified reimplementation (no check) |
| 1 | MVRV_EXTREME_BANDS | B-anchor | clearly worse | family B (rule ours) |
| 1 | AVG_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 1 | INVESTOR_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 1 | MA2Y_MULT | B-anchor | clearly worse | family B (rule ours) |
| 1 | AHR999 | B-signal | lower | family B (rule ours) |
| 1 | PI_CYCLE | B-signal | lower | family B (rule ours) |
| 1 | PI_CYCLE_BOTTOM | B-signal | lower | family B (rule ours) |
| 1 | BPT_BANDS | B-signal | lower | family B (rule ours) |
| 1 | MACD_12_26_9 | B-signal | lower | family B (rule ours) |
| 1 | BOLLINGER_PB | B-signal | lower | family B (rule ours) |
| 1 | MA_50_200 | B-signal | tied | family B (rule ours) |
| 1 | GARCH_11_T | A-wf | clearly worse | unverified reimplementation (check failed) |
| 1 | TSMOM | A-wf | lower | unverified reimplementation (no check) |
| 1 | NVT_SIGNAL | B-signal | tied | family B (rule ours) |
| 180 | PLANC_T1 | A-wf | clearly worse | unverified reimplementation (no check) |
| 180 | PLANC_T3 | A-wf | clearly worse | unverified reimplementation (no check) |
| 180 | PLANC_T4 | A-wf | clearly worse | unverified reimplementation (no check) |
| 180 | SANTOSTASI_QUANTILE_GH | A-wf | clearly worse | unverified reimplementation (no check) |
| 180 | SANTOSTASI_PL | A-fixed | tied | A-fixed (shown, never counted) |
| 180 | DACOINMINSTER | A-fixed | tied | A-fixed (shown, never counted) |
| 180 | BURGER_CORRIDOR | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 180 | LOGGROWTH_GENERIC | A-wf | clearly worse | unverified reimplementation (check failed) |
| 180 | S2F_PLANB | A-wf | clearly worse | unverified reimplementation (check failed) |
| 180 | S2F_PLANB_FIXED | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 180 | S2I | A-wf | clearly worse | unverified reimplementation (no check) |
| 180 | RAINBOW_2014 | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 180 | METCALFE_ADDR | A-wf | clearly worse | unverified reimplementation (no check) |
| 180 | REALIZED_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 180 | MA200W | B-anchor | clearly worse | family B (rule ours) |
| 180 | MA4Y | B-anchor | clearly worse | family B (rule ours) |
| 180 | MAYER | B-anchor | clearly worse | family B (rule ours) |
| 180 | GOLDEN_RATIO | B-anchor | clearly worse | family B (rule ours) |
| 180 | THERMOCAP | B-anchor | clearly worse | family B (rule ours) |
| 180 | DELTA_CAP | B-anchor | clearly worse | family B (rule ours) |
| 180 | TOP_CAP | B-anchor | clearly worse | family B (rule ours) |
| 180 | MVRV | B-signal | tied | family B (rule ours) |
| 180 | MVRV_Z | B-signal | tied | family B (rule ours) |
| 180 | PUELL | B-signal | tied | family B (rule ours) |
| 180 | HASH_RIBBONS | B-signal | lower | family B (rule ours) |
| 180 | FEAR_GREED | B-signal | lower | family B (rule ours) |
| 180 | M2 | B-signal | tied | family B (rule ours) |
| 180 | RSI_14 | B-signal | tied | family B (rule ours) |
| 180 | R1 | R | clearly worse | family R (report-only) |
| 180 | R2 | R | tied | family R (report-only) |
| 180 | S2F_463D | A-wf | clearly worse | unverified reimplementation (no check) |
| 180 | S2FX | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 180 | HALVING_GEOMEAN | A-wf | clearly worse | unverified reimplementation (no check) |
| 180 | MVRV_EXTREME_BANDS | B-anchor | clearly worse | family B (rule ours) |
| 180 | AVG_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 180 | INVESTOR_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 180 | MA2Y_MULT | B-anchor | clearly worse | family B (rule ours) |
| 180 | AHR999 | B-signal | tied | family B (rule ours) |
| 180 | PI_CYCLE | B-signal | tied | family B (rule ours) |
| 180 | PI_CYCLE_BOTTOM | B-signal | tied | family B (rule ours) |
| 180 | BPT_BANDS | B-signal | clearly worse | family B (rule ours) |
| 180 | MACD_12_26_9 | B-signal | lower | family B (rule ours) |
| 180 | BOLLINGER_PB | B-signal | tied | family B (rule ours) |
| 180 | MA_50_200 | B-signal | tied | family B (rule ours) |
| 180 | GARCH_11_T | A-wf | clearly worse | unverified reimplementation (check failed) |
| 180 | TSMOM | A-wf | clearly worse | unverified reimplementation (no check) |
| 180 | NVT_SIGNAL | B-signal | lower | family B (rule ours) |
| 1826 | PLANC_T1 | A-wf | clearly worse | unverified reimplementation (no check) |
| 1826 | PLANC_T3 | A-wf | clearly worse | unverified reimplementation (no check) |
| 1826 | PLANC_T4 | A-wf | clearly worse | unverified reimplementation (no check) |
| 1826 | SANTOSTASI_QUANTILE_GH | A-wf | clearly worse | unverified reimplementation (no check) |
| 1826 | DACOINMINSTER | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1826 | BURGER_CORRIDOR | A-fixed | tied | A-fixed (shown, never counted) |
| 1826 | LOGGROWTH_GENERIC | A-wf | clearly worse | unverified reimplementation (check failed) |
| 1826 | S2F_PLANB | A-wf | clearly worse | unverified reimplementation (check failed) |
| 1826 | S2F_PLANB_FIXED | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1826 | S2I | A-wf | clearly worse | unverified reimplementation (no check) |
| 1826 | RAINBOW_2014 | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1826 | METCALFE_ADDR | A-wf | clearly worse | unverified reimplementation (no check) |
| 1826 | S2F_463D | A-wf | clearly worse | unverified reimplementation (no check) |
| 1826 | S2FX | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 1826 | GARCH_11_T | A-wf | clearly worse | unverified reimplementation (check failed) |
| 1826 | TSMOM | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | B_LINE | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | CYCLE_REPEAT | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | PLANC_T1 | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | PLANC_T3 | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | PLANC_T4 | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | SANTOSTASI_QUANTILE_GH | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | SANTOSTASI_PL | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 30 | DACOINMINSTER | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 30 | BURGER_CORRIDOR | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 30 | LOGGROWTH_GENERIC | A-wf | clearly worse | unverified reimplementation (check failed) |
| 30 | S2F_PLANB | A-wf | clearly worse | unverified reimplementation (check failed) |
| 30 | S2F_PLANB_FIXED | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 30 | S2I | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | RAINBOW_2014 | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 30 | METCALFE_ADDR | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | REALIZED_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 30 | MA200W | B-anchor | clearly worse | family B (rule ours) |
| 30 | MA4Y | B-anchor | clearly worse | family B (rule ours) |
| 30 | MAYER | B-anchor | clearly worse | family B (rule ours) |
| 30 | GOLDEN_RATIO | B-anchor | clearly worse | family B (rule ours) |
| 30 | THERMOCAP | B-anchor | clearly worse | family B (rule ours) |
| 30 | DELTA_CAP | B-anchor | clearly worse | family B (rule ours) |
| 30 | TOP_CAP | B-anchor | clearly worse | family B (rule ours) |
| 30 | MVRV | B-signal | clearly worse | family B (rule ours) |
| 30 | MVRV_Z | B-signal | clearly worse | family B (rule ours) |
| 30 | PUELL | B-signal | lower | family B (rule ours) |
| 30 | HASH_RIBBONS | B-signal | clearly worse | family B (rule ours) |
| 30 | FEAR_GREED | B-signal | tied | family B (rule ours) |
| 30 | M2 | B-signal | lower | family B (rule ours) |
| 30 | RSI_14 | B-signal | lower | family B (rule ours) |
| 30 | R1 | R | lower | family R (report-only) |
| 30 | R2 | R | lower | family R (report-only) |
| 30 | S2F_463D | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | S2FX | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 30 | HALVING_GEOMEAN | A-wf | clearly worse | unverified reimplementation (no check) |
| 30 | MVRV_EXTREME_BANDS | B-anchor | clearly worse | family B (rule ours) |
| 30 | AVG_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 30 | INVESTOR_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 30 | MA2Y_MULT | B-anchor | clearly worse | family B (rule ours) |
| 30 | AHR999 | B-signal | lower | family B (rule ours) |
| 30 | PI_CYCLE | B-signal | lower | family B (rule ours) |
| 30 | PI_CYCLE_BOTTOM | B-signal | tied | family B (rule ours) |
| 30 | BPT_BANDS | B-signal | tied | family B (rule ours) |
| 30 | MACD_12_26_9 | B-signal | lower | family B (rule ours) |
| 30 | BOLLINGER_PB | B-signal | lower | family B (rule ours) |
| 30 | MA_50_200 | B-signal | lower | family B (rule ours) |
| 30 | GARCH_11_T | A-wf | lower | unverified reimplementation (check failed) |
| 30 | TSMOM | A-wf | lower | unverified reimplementation (no check) |
| 30 | NVT_SIGNAL | B-signal | clearly worse | family B (rule ours) |
| 365 | PLANC_T1 | A-wf | tied | unverified reimplementation (no check) |
| 365 | PLANC_T3 | A-wf | tied | unverified reimplementation (no check) |
| 365 | PLANC_T4 | A-wf | tied | unverified reimplementation (no check) |
| 365 | SANTOSTASI_QUANTILE_GH | A-wf | tied | unverified reimplementation (no check) |
| 365 | SANTOSTASI_PL | A-fixed | tied | A-fixed (shown, never counted) |
| 365 | DACOINMINSTER | A-fixed | tied | A-fixed (shown, never counted) |
| 365 | BURGER_CORRIDOR | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 365 | LOGGROWTH_GENERIC | A-wf | clearly worse | unverified reimplementation (check failed) |
| 365 | S2F_PLANB | A-wf | clearly worse | unverified reimplementation (check failed) |
| 365 | S2F_PLANB_FIXED | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 365 | S2I | A-wf | clearly worse | unverified reimplementation (no check) |
| 365 | RAINBOW_2014 | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 365 | METCALFE_ADDR | A-wf | clearly worse | unverified reimplementation (no check) |
| 365 | REALIZED_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 365 | MA200W | B-anchor | clearly worse | family B (rule ours) |
| 365 | MA4Y | B-anchor | clearly worse | family B (rule ours) |
| 365 | MAYER | B-anchor | clearly worse | family B (rule ours) |
| 365 | GOLDEN_RATIO | B-anchor | clearly worse | family B (rule ours) |
| 365 | THERMOCAP | B-anchor | clearly worse | family B (rule ours) |
| 365 | DELTA_CAP | B-anchor | clearly worse | family B (rule ours) |
| 365 | TOP_CAP | B-anchor | clearly worse | family B (rule ours) |
| 365 | MVRV | B-signal | clearly worse | family B (rule ours) |
| 365 | MVRV_Z | B-signal | clearly worse | family B (rule ours) |
| 365 | PUELL | B-signal | tied | family B (rule ours) |
| 365 | HASH_RIBBONS | B-signal | clearly worse | family B (rule ours) |
| 365 | FEAR_GREED | B-signal | tied | family B (rule ours) |
| 365 | M2 | B-signal | clearly worse | family B (rule ours) |
| 365 | RSI_14 | B-signal | tied | family B (rule ours) |
| 365 | R1 | R | clearly worse | family R (report-only) |
| 365 | R2 | R | tied | family R (report-only) |
| 365 | S2F_463D | A-wf | clearly worse | unverified reimplementation (no check) |
| 365 | S2FX | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 365 | HALVING_GEOMEAN | A-wf | clearly worse | unverified reimplementation (no check) |
| 365 | MVRV_EXTREME_BANDS | B-anchor | clearly worse | family B (rule ours) |
| 365 | AVG_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 365 | INVESTOR_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 365 | MA2Y_MULT | B-anchor | clearly worse | family B (rule ours) |
| 365 | AHR999 | B-signal | tied | family B (rule ours) |
| 365 | PI_CYCLE | B-signal | tied | family B (rule ours) |
| 365 | PI_CYCLE_BOTTOM | B-signal | tied | family B (rule ours) |
| 365 | BPT_BANDS | B-signal | clearly worse | family B (rule ours) |
| 365 | MACD_12_26_9 | B-signal | tied | family B (rule ours) |
| 365 | BOLLINGER_PB | B-signal | tied | family B (rule ours) |
| 365 | MA_50_200 | B-signal | clearly worse | family B (rule ours) |
| 365 | GARCH_11_T | A-wf | clearly worse | unverified reimplementation (check failed) |
| 365 | TSMOM | A-wf | clearly worse | unverified reimplementation (no check) |
| 365 | NVT_SIGNAL | B-signal | tied | family B (rule ours) |
| 3652 | PLANC_T1 | A-wf | clearly worse | unverified reimplementation (no check) |
| 3652 | PLANC_T3 | A-wf | clearly worse | unverified reimplementation (no check) |
| 3652 | PLANC_T4 | A-wf | lower | unverified reimplementation (no check) |
| 3652 | SANTOSTASI_QUANTILE_GH | A-wf | clearly worse | unverified reimplementation (no check) |
| 3652 | DACOINMINSTER | A-fixed | lower | A-fixed (shown, never counted) |
| 3652 | LOGGROWTH_GENERIC | A-wf | clearly worse | unverified reimplementation (check failed) |
| 3652 | S2F_PLANB | A-wf | clearly worse | unverified reimplementation (check failed) |
| 3652 | S2I | A-wf | clearly worse | unverified reimplementation (no check) |
| 3652 | RAINBOW_2014 | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 3652 | METCALFE_ADDR | A-wf | clearly worse | unverified reimplementation (no check) |
| 3652 | S2F_463D | A-wf | clearly worse | unverified reimplementation (no check) |
| 3652 | GARCH_11_T | A-wf | clearly worse | unverified reimplementation (check failed) |
| 7 | B_LINE | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | CYCLE_REPEAT | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | PLANC_T1 | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | PLANC_T3 | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | PLANC_T4 | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | PLANC_PERCENTILE | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 7 | SANTOSTASI_QUANTILE_GH | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | SANTOSTASI_PL | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 7 | DACOINMINSTER | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 7 | BURGER_CORRIDOR | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 7 | LOGGROWTH_GENERIC | A-wf | clearly worse | unverified reimplementation (check failed) |
| 7 | S2F_PLANB | A-wf | clearly worse | unverified reimplementation (check failed) |
| 7 | S2F_PLANB_FIXED | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 7 | S2I | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | RAINBOW_2014 | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 7 | METCALFE_ADDR | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | MONSTER_BITCOIN_COM | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 7 | MONSTER_FAIRPRICE | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 7 | REALIZED_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 7 | MA200W | B-anchor | clearly worse | family B (rule ours) |
| 7 | MA4Y | B-anchor | clearly worse | family B (rule ours) |
| 7 | MAYER | B-anchor | clearly worse | family B (rule ours) |
| 7 | GOLDEN_RATIO | B-anchor | clearly worse | family B (rule ours) |
| 7 | THERMOCAP | B-anchor | clearly worse | family B (rule ours) |
| 7 | DELTA_CAP | B-anchor | clearly worse | family B (rule ours) |
| 7 | TOP_CAP | B-anchor | clearly worse | family B (rule ours) |
| 7 | MVRV | B-signal | clearly worse | family B (rule ours) |
| 7 | MVRV_Z | B-signal | clearly worse | family B (rule ours) |
| 7 | PUELL | B-signal | lower | family B (rule ours) |
| 7 | HASH_RIBBONS | B-signal | tied | family B (rule ours) |
| 7 | FEAR_GREED | B-signal | lower | family B (rule ours) |
| 7 | M2 | B-signal | clearly worse | family B (rule ours) |
| 7 | RSI_14 | B-signal | clearly worse | family B (rule ours) |
| 7 | R1 | R | lower | family R (report-only) |
| 7 | R2 | R | lower | family R (report-only) |
| 7 | S2F_463D | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | S2FX | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 7 | HALVING_GEOMEAN | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | MVRV_EXTREME_BANDS | B-anchor | clearly worse | family B (rule ours) |
| 7 | AVG_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 7 | INVESTOR_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 7 | MA2Y_MULT | B-anchor | clearly worse | family B (rule ours) |
| 7 | AHR999 | B-signal | tied | family B (rule ours) |
| 7 | PI_CYCLE | B-signal | tied | family B (rule ours) |
| 7 | PI_CYCLE_BOTTOM | B-signal | tied | family B (rule ours) |
| 7 | BPT_BANDS | B-signal | tied | family B (rule ours) |
| 7 | MACD_12_26_9 | B-signal | lower | family B (rule ours) |
| 7 | BOLLINGER_PB | B-signal | tied | family B (rule ours) |
| 7 | MA_50_200 | B-signal | lower | family B (rule ours) |
| 7 | GARCH_11_T | A-wf | tied | unverified reimplementation (check failed) |
| 7 | TSMOM | A-wf | clearly worse | unverified reimplementation (no check) |
| 7 | NVT_SIGNAL | B-signal | clearly worse | family B (rule ours) |
| 90 | B_LINE | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | CYCLE_REPEAT | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | PLANC_T1 | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | PLANC_T3 | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | PLANC_T4 | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | SANTOSTASI_QUANTILE_GH | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | SANTOSTASI_PL | A-fixed | tied | A-fixed (shown, never counted) |
| 90 | DACOINMINSTER | A-fixed | tied | A-fixed (shown, never counted) |
| 90 | BURGER_CORRIDOR | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 90 | LOGGROWTH_GENERIC | A-wf | clearly worse | unverified reimplementation (check failed) |
| 90 | S2F_PLANB | A-wf | clearly worse | unverified reimplementation (check failed) |
| 90 | S2F_PLANB_FIXED | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 90 | S2I | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | RAINBOW_2014 | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 90 | METCALFE_ADDR | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | REALIZED_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 90 | MA200W | B-anchor | tied | family B (rule ours) |
| 90 | MA4Y | B-anchor | tied | family B (rule ours) |
| 90 | MAYER | B-anchor | clearly worse | family B (rule ours) |
| 90 | GOLDEN_RATIO | B-anchor | clearly worse | family B (rule ours) |
| 90 | THERMOCAP | B-anchor | clearly worse | family B (rule ours) |
| 90 | DELTA_CAP | B-anchor | clearly worse | family B (rule ours) |
| 90 | TOP_CAP | B-anchor | clearly worse | family B (rule ours) |
| 90 | MVRV | B-signal | clearly worse | family B (rule ours) |
| 90 | MVRV_Z | B-signal | clearly worse | family B (rule ours) |
| 90 | PUELL | B-signal | clearly worse | family B (rule ours) |
| 90 | HASH_RIBBONS | B-signal | clearly worse | family B (rule ours) |
| 90 | FEAR_GREED | B-signal | lower | family B (rule ours) |
| 90 | M2 | B-signal | tied | family B (rule ours) |
| 90 | RSI_14 | B-signal | lower | family B (rule ours) |
| 90 | R1 | R | tied | family R (report-only) |
| 90 | R2 | R | lower | family R (report-only) |
| 90 | S2F_463D | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | S2FX | A-fixed | clearly worse | A-fixed (shown, never counted) |
| 90 | HALVING_GEOMEAN | A-wf | clearly worse | unverified reimplementation (no check) |
| 90 | MVRV_EXTREME_BANDS | B-anchor | tied | family B (rule ours) |
| 90 | AVG_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 90 | INVESTOR_PRICE | B-anchor | clearly worse | family B (rule ours) |
| 90 | MA2Y_MULT | B-anchor | clearly worse | family B (rule ours) |
| 90 | AHR999 | B-signal | lower | family B (rule ours) |
| 90 | PI_CYCLE | B-signal | tied | family B (rule ours) |
| 90 | PI_CYCLE_BOTTOM | B-signal | lower | family B (rule ours) |
| 90 | BPT_BANDS | B-signal | tied | family B (rule ours) |
| 90 | MACD_12_26_9 | B-signal | lower | family B (rule ours) |
| 90 | BOLLINGER_PB | B-signal | lower | family B (rule ours) |
| 90 | MA_50_200 | B-signal | tied | family B (rule ours) |
| 90 | GARCH_11_T | A-wf | lower | unverified reimplementation (check failed) |
| 90 | TSMOM | A-wf | lower | unverified reimplementation (no check) |
| 90 | NVT_SIGNAL | B-signal | clearly worse | family B (rule ours) |

## Secondary windows W19 and W22 (PROTOCOL § 3; rival minus shipped on the same origins; written by page_counts.py)

| h | id | primary diff | W19 n | W19 diff | W19 same sign | W22 n | W22 diff | W22 same sign |
|---|---|---|---|---|---|---|---|---|
| 1 | C_LINE | 0.9310 | 415 | 0.7980 | True | 259 | 0.6029 | True |
| 1 | B_LINE | 0.9046 | 415 | 0.7693 | True | 259 | 0.5492 | True |
| 1 | CYCLE_REPEAT | 0.0395 | 415 | 0.0325 | True | 259 | 0.0311 | True |
| 1 | PLANC_T1 | 0.8656 | 415 | 0.7200 | True | 259 | 0.6060 | True |
| 1 | PLANC_T3 | 0.8201 | 415 | 0.6677 | True | 259 | 0.5436 | True |
| 1 | PLANC_T4 | 0.7434 | 415 | 0.6595 | True | 259 | 0.5653 | True |
| 1 | PLANC_PERCENTILE | 0.9239 | 3 | 0.9239 | True | 3 | 0.9239 | True |
| 1 | SANTOSTASI_QUANTILE_GH | 0.8656 | 415 | 0.7200 | True | 259 | 0.6060 | True |
| 1 | SANTOSTASI_PL | 0.5670 | 150 | 0.5670 | True | 150 | 0.5670 | True |
| 1 | DACOINMINSTER | 0.7457 | 415 | 0.6852 | True | 259 | 0.5194 | True |
| 1 | BURGER_CORRIDOR | 0.8021 | 380 | 0.8021 | True | 259 | 0.7258 | True |
| 1 | LPPL_PERRENOD_M1A | 1.0756 | 415 | 1.1513 | True | 259 | 0.5993 | True |
| 1 | LPPL_PERRENOD_M1C | 0.8559 | 415 | 0.9334 | True | 259 | 0.5345 | True |
| 1 | BAQUERO_ORIGIN_SHIFT | 0.9695 | 415 | 0.8301 | True | 259 | 0.6539 | True |
| 1 | LOGGROWTH_GENERIC | 0.7748 | 415 | 0.6793 | True | 259 | 0.5409 | True |
| 1 | S2F_PLANB | 1.0365 | 415 | 1.0391 | True | 259 | 1.2114 | True |
| 1 | S2F_PLANB_FIXED | 2.0552 | 404 | 2.0552 | True | 259 | 2.8977 | True |
| 1 | S2I | 1.1811 | 415 | 1.1811 | True | 259 | 1.4146 | True |
| 1 | RAINBOW_2014 | 1.7665 | 415 | 1.7117 | True | 259 | 1.8285 | True |
| 1 | METCALFE_ADDR | 2.9522 | 415 | 3.1916 | True | 259 | 3.7289 | True |
| 1 | MONSTER_BITCOIN_COM | 1.1451 | 3 | 1.1451 | True | 3 | 1.1451 | True |
| 1 | MONSTER_FAIRPRICE | 1.7449 | 3 | 1.7449 | True | 3 | 1.7449 | True |
| 1 | MULTI_SIGMOID | 0.8326 | 415 | 0.8975 | True | 259 | 0.6010 | True |
| 1 | REALIZED_PRICE | 0.3089 | 415 | 0.2708 | True | 259 | 0.2245 | True |
| 1 | MA200W | 0.3363 | 415 | 0.3055 | True | 259 | 0.2777 | True |
| 1 | MA4Y | 0.3333 | 415 | 0.3141 | True | 259 | 0.2998 | True |
| 1 | MAYER | 0.0671 | 415 | 0.0541 | True | 259 | 0.0345 | True |
| 1 | GOLDEN_RATIO | 0.1410 | 415 | 0.1153 | True | 259 | 0.0854 | True |
| 1 | THERMOCAP | 1.3796 | 415 | 1.3691 | True | 259 | 1.4601 | True |
| 1 | DELTA_CAP | 0.6802 | 415 | 0.5922 | True | 259 | 0.4754 | True |
| 1 | TOP_CAP | 1.5316 | 415 | 1.3248 | True | 259 | 1.0691 | True |
| 1 | MVRV | 0.0001 | 415 | 0.0000 | True | 259 | -0.0002 | False |
| 1 | MVRV_Z | 0.0004 | 415 | 0.0003 | True | 259 | -0.0002 | False |
| 1 | PUELL | -0.0001 | 415 | -0.0001 | True | 259 | -0.0001 | True |
| 1 | HASH_RIBBONS | -0.0001 | 415 | -0.0001 | True | 259 | -0.0001 | True |
| 1 | FEAR_GREED | -0.0003 | 382 | -0.0003 | True | 259 | -0.0002 | True |
| 1 | M2 | 0.0002 | 415 | 0.0002 | True | 259 | -0.0001 | False |
| 1 | RSI_14 | 0.0001 | 415 | -0.0001 | False | 259 | -0.0004 | False |
| 1 | DVOL | -0.0024 | 259 | -0.0024 | True | 259 | -0.0024 | True |
| 1 | R1 | -0.0002 | 41 | -0.0008 | True | 27 | -0.0008 | True |
| 1 | R2 | 0.0075 | 41 | 0.0059 | True | 27 | 0.0051 | True |
| 1 | S2F_463D | 1.0582 | 415 | 1.0662 | True | 259 | 1.2335 | True |
| 1 | S2FX | 4.8250 | 346 | 4.8250 | True | 259 | 5.7206 | True |
| 1 | HALVING_GEOMEAN | 1.4190 | 398 | 1.3451 | True | 254 | 1.4870 | True |
| 1 | MVRV_EXTREME_BANDS | 0.4004 | 415 | 0.3364 | True | 259 | 0.2398 | True |
| 1 | AVG_PRICE | 0.8480 | 415 | 0.8392 | True | 259 | 0.9088 | True |
| 1 | INVESTOR_PRICE | 0.5373 | 415 | 0.4603 | True | 259 | 0.3457 | True |
| 1 | MA2Y_MULT | 0.4326 | 415 | 0.3638 | True | 259 | 0.2517 | True |
| 1 | AHR999 | -0.0000 | 415 | -0.0000 | True | 259 | -0.0000 | True |
| 1 | PI_CYCLE | -0.0001 | 415 | -0.0002 | True | 259 | -0.0001 | True |
| 1 | PI_CYCLE_BOTTOM | -0.0001 | 415 | -0.0002 | True | 259 | -0.0002 | True |
| 1 | BPT_BANDS | -0.0001 | 415 | -0.0001 | True | 259 | -0.0002 | True |
| 1 | EUTHYMIA | -0.0001 | 415 | -0.0002 | True | 259 | -0.0001 | True |
| 1 | MACD_12_26_9 | -0.0000 | 415 | -0.0000 | True | 259 | -0.0001 | True |
| 1 | BOLLINGER_PB | -0.0003 | 415 | -0.0005 | True | 259 | -0.0006 | True |
| 1 | MA_50_200 | 0.0000 | 415 | 0.0000 | True | 259 | -0.0000 | False |
| 1 | GARCH_11_T | 0.0019 | 415 | 0.0024 | True | 259 | 0.0008 | True |
| 1 | TSMOM | -0.0002 | 415 | -0.0002 | True | 259 | -0.0002 | True |
| 1 | NVT_SIGNAL | 0.0001 | 415 | 0.0000 | True | 259 | -0.0000 | False |
| 180 | C_LINE | 0.0772 | 390 | 0.0650 | True | 234 | 0.1189 | True |
| 180 | B_LINE | 0.0584 | 390 | 0.0478 | True | 234 | 0.0511 | True |
| 180 | CYCLE_REPEAT | 0.0914 | 390 | 0.0943 | True | 234 | 0.0916 | True |
| 180 | PLANC_T1 | 0.1027 | 390 | 0.0513 | True | 234 | 0.0852 | True |
| 180 | PLANC_T3 | 0.0709 | 390 | 0.0660 | True | 234 | 0.0681 | True |
| 180 | PLANC_T4 | 0.0546 | 390 | 0.0493 | True | 234 | 0.0439 | True |
| 180 | SANTOSTASI_QUANTILE_GH | 0.1027 | 390 | 0.0513 | True | 234 | 0.0852 | True |
| 180 | SANTOSTASI_PL | 0.0422 | 125 | 0.0422 | True | 125 | 0.0422 | True |
| 180 | DACOINMINSTER | 0.0424 | 390 | 0.0411 | True | 234 | 0.0007 | True |
| 180 | BURGER_CORRIDOR | 0.1049 | 355 | 0.1049 | True | 234 | 0.1251 | True |
| 180 | LPPL_PERRENOD_M1A | 0.0890 | 390 | 0.0845 | True | 234 | 0.0489 | True |
| 180 | LPPL_PERRENOD_M1C | 0.1403 | 390 | 0.1528 | True | 234 | 0.1052 | True |
| 180 | BAQUERO_ORIGIN_SHIFT | 0.1051 | 390 | 0.1044 | True | 234 | 0.1850 | True |
| 180 | LOGGROWTH_GENERIC | 0.1024 | 390 | 0.0760 | True | 234 | 0.0507 | True |
| 180 | S2F_PLANB | 0.2924 | 390 | 0.3256 | True | 234 | 0.5403 | True |
| 180 | S2F_PLANB_FIXED | 0.3034 | 379 | 0.3034 | True | 234 | 0.4681 | True |
| 180 | S2I | 0.2586 | 390 | 0.3120 | True | 234 | 0.5695 | True |
| 180 | RAINBOW_2014 | 0.6322 | 390 | 0.6810 | True | 234 | 0.8188 | True |
| 180 | METCALFE_ADDR | 0.6775 | 390 | 0.7830 | True | 234 | 0.9021 | True |
| 180 | MULTI_SIGMOID | 0.1802 | 390 | 0.1207 | True | 234 | 0.1273 | True |
| 180 | REALIZED_PRICE | 0.1695 | 390 | 0.1255 | True | 234 | 0.1288 | True |
| 180 | MA200W | 0.1614 | 390 | 0.1459 | True | 234 | 0.1296 | True |
| 180 | MA4Y | 0.1611 | 390 | 0.1547 | True | 234 | 0.1321 | True |
| 180 | MAYER | 0.1505 | 390 | 0.1282 | True | 234 | 0.1017 | True |
| 180 | GOLDEN_RATIO | 0.1284 | 390 | 0.0933 | True | 234 | 0.0801 | True |
| 180 | THERMOCAP | 0.9228 | 390 | 0.9454 | True | 234 | 0.9741 | True |
| 180 | DELTA_CAP | 0.3419 | 390 | 0.3324 | True | 234 | 0.3302 | True |
| 180 | TOP_CAP | 0.7881 | 390 | 0.8132 | True | 234 | 0.8403 | True |
| 180 | MVRV | 0.0158 | 390 | 0.0308 | True | 234 | 0.0163 | True |
| 180 | MVRV_Z | 0.0080 | 390 | 0.0229 | True | 234 | 0.0102 | True |
| 180 | PUELL | 0.0012 | 390 | 0.0041 | True | 234 | -0.0047 | False |
| 180 | HASH_RIBBONS | -0.0007 | 390 | -0.0022 | True | 234 | -0.0024 | True |
| 180 | FEAR_GREED | -0.0042 | 360 | -0.0042 | True | 234 | -0.0042 | True |
| 180 | M2 | 0.0132 | 390 | 0.0133 | True | 234 | -0.0047 | False |
| 180 | RSI_14 | 0.0024 | 390 | 0.0072 | True | 234 | 0.0052 | True |
| 180 | R1 | 0.1341 | 39 | 0.1168 | True | 25 | 0.0839 | True |
| 180 | R2 | 0.0541 | 39 | 0.0635 | True | 25 | -0.0027 | False |
| 180 | S2F_463D | 0.3067 | 390 | 0.3614 | True | 234 | 0.5315 | True |
| 180 | S2FX | 1.0061 | 321 | 1.0061 | True | 234 | 1.1425 | True |
| 180 | HALVING_GEOMEAN | 0.5279 | 321 | 0.5885 | True | 203 | 0.6948 | True |
| 180 | MVRV_EXTREME_BANDS | 0.0862 | 390 | 0.0616 | True | 234 | 0.0207 | True |
| 180 | AVG_PRICE | 0.5190 | 390 | 0.5135 | True | 234 | 0.4939 | True |
| 180 | INVESTOR_PRICE | 0.2232 | 390 | 0.2003 | True | 234 | 0.1941 | True |
| 180 | MA2Y_MULT | 0.1355 | 390 | 0.1040 | True | 234 | 0.0827 | True |
| 180 | AHR999 | 0.0027 | 390 | 0.0046 | True | 234 | 0.0030 | True |
| 180 | PI_CYCLE | 0.0175 | 390 | 0.0225 | True | 234 | 0.0040 | True |
| 180 | PI_CYCLE_BOTTOM | 0.0051 | 390 | 0.0104 | True | 234 | -0.0018 | False |
| 180 | BPT_BANDS | 0.0211 | 390 | 0.0198 | True | 234 | 0.0098 | True |
| 180 | EUTHYMIA | 0.0392 | 390 | 0.0200 | True | 234 | 0.0058 | True |
| 180 | MACD_12_26_9 | -0.0012 | 390 | -0.0013 | True | 234 | -0.0007 | True |
| 180 | BOLLINGER_PB | 0.0023 | 390 | 0.0043 | True | 234 | 0.0051 | True |
| 180 | MA_50_200 | 0.0141 | 390 | 0.0097 | True | 234 | -0.0043 | False |
| 180 | GARCH_11_T | 0.0631 | 390 | 0.0346 | True | 234 | 0.0027 | True |
| 180 | TSMOM | 0.0724 | 390 | 0.0624 | True | 234 | 0.0187 | True |
| 180 | NVT_SIGNAL | -0.0152 | 390 | -0.0215 | True | 234 | -0.0158 | True |
| 1826 | C_LINE | 0.0859 | 155 | -0.0058 | False | 0 | - | - |
| 1826 | B_LINE | 0.0000 | 155 | 0.0000 | True | 0 | - | - |
| 1826 | PLANC_T1 | 0.0508 | 155 | -0.0340 | False | 0 | - | - |
| 1826 | PLANC_T3 | 0.0113 | 155 | 0.0130 | True | 0 | - | - |
| 1826 | PLANC_T4 | 0.0294 | 155 | 0.0365 | True | 0 | - | - |
| 1826 | SANTOSTASI_QUANTILE_GH | 0.0508 | 155 | -0.0340 | False | 0 | - | - |
| 1826 | DACOINMINSTER | 0.0006 | 155 | 0.0198 | True | 0 | - | - |
| 1826 | BURGER_CORRIDOR | 0.0125 | 120 | 0.0125 | True | 0 | - | - |
| 1826 | LPPL_PERRENOD_M1A | 0.0392 | 155 | 0.0748 | True | 0 | - | - |
| 1826 | LPPL_PERRENOD_M1C | 0.0266 | 155 | 0.0326 | True | 0 | - | - |
| 1826 | BAQUERO_ORIGIN_SHIFT | 0.1387 | 155 | 0.1384 | True | 0 | - | - |
| 1826 | LOGGROWTH_GENERIC | 0.5366 | 155 | 0.4874 | True | 0 | - | - |
| 1826 | S2F_PLANB | 0.7918 | 155 | 1.0984 | True | 0 | - | - |
| 1826 | S2F_PLANB_FIXED | 0.7401 | 144 | 0.7401 | True | 0 | - | - |
| 1826 | S2I | 0.6294 | 155 | 1.0213 | True | 0 | - | - |
| 1826 | RAINBOW_2014 | 0.7312 | 155 | 0.7109 | True | 0 | - | - |
| 1826 | METCALFE_ADDR | 1.3438 | 155 | 1.3808 | True | 0 | - | - |
| 1826 | MULTI_SIGMOID | 0.8878 | 155 | 0.8454 | True | 0 | - | - |
| 1826 | S2F_463D | 0.8720 | 155 | 1.0582 | True | 0 | - | - |
| 1826 | S2FX | 1.7546 | 86 | 1.7546 | True | 0 | - | - |
| 1826 | GARCH_11_T | 0.5629 | 155 | 0.3800 | True | 0 | - | - |
| 1826 | TSMOM | 1.1842 | 155 | 1.1610 | True | 0 | - | - |
| 30 | C_LINE | 0.6294 | 411 | 0.5320 | True | 255 | 0.3904 | True |
| 30 | B_LINE | 0.5999 | 411 | 0.5093 | True | 255 | 0.3467 | True |
| 30 | CYCLE_REPEAT | 0.2242 | 411 | 0.1525 | True | 255 | 0.1207 | True |
| 30 | PLANC_T1 | 0.5933 | 411 | 0.4846 | True | 255 | 0.4008 | True |
| 30 | PLANC_T3 | 0.5303 | 411 | 0.4332 | True | 255 | 0.3526 | True |
| 30 | PLANC_T4 | 0.4613 | 411 | 0.3952 | True | 255 | 0.3485 | True |
| 30 | SANTOSTASI_QUANTILE_GH | 0.5933 | 411 | 0.4846 | True | 255 | 0.4008 | True |
| 30 | SANTOSTASI_PL | 0.3828 | 146 | 0.3828 | True | 146 | 0.3828 | True |
| 30 | DACOINMINSTER | 0.4196 | 411 | 0.3814 | True | 255 | 0.2811 | True |
| 30 | BURGER_CORRIDOR | 0.5275 | 376 | 0.5275 | True | 255 | 0.5139 | True |
| 30 | LPPL_PERRENOD_M1A | 0.7892 | 411 | 0.8557 | True | 255 | 0.4616 | True |
| 30 | LPPL_PERRENOD_M1C | 0.5926 | 411 | 0.6550 | True | 255 | 0.3730 | True |
| 30 | BAQUERO_ORIGIN_SHIFT | 0.6727 | 411 | 0.5698 | True | 255 | 0.4434 | True |
| 30 | LOGGROWTH_GENERIC | 0.5500 | 411 | 0.4501 | True | 255 | 0.3428 | True |
| 30 | S2F_PLANB | 0.7764 | 411 | 0.8067 | True | 255 | 1.0198 | True |
| 30 | S2F_PLANB_FIXED | 1.9151 | 400 | 1.9151 | True | 255 | 2.8973 | True |
| 30 | S2I | 0.9135 | 411 | 0.9467 | True | 255 | 1.2370 | True |
| 30 | RAINBOW_2014 | 1.5030 | 411 | 1.5066 | True | 255 | 1.7366 | True |
| 30 | METCALFE_ADDR | 2.5532 | 411 | 2.8791 | True | 255 | 3.4838 | True |
| 30 | MULTI_SIGMOID | 0.5250 | 411 | 0.5368 | True | 255 | 0.3761 | True |
| 30 | REALIZED_PRICE | 0.1727 | 411 | 0.1352 | True | 255 | 0.0961 | True |
| 30 | MA200W | 0.1428 | 411 | 0.1246 | True | 255 | 0.1007 | True |
| 30 | MA4Y | 0.1512 | 411 | 0.1362 | True | 255 | 0.1116 | True |
| 30 | MAYER | 0.0488 | 411 | 0.0333 | True | 255 | 0.0154 | True |
| 30 | GOLDEN_RATIO | 0.0587 | 411 | 0.0416 | True | 255 | 0.0242 | True |
| 30 | THERMOCAP | 1.1410 | 411 | 1.1518 | True | 255 | 1.2423 | True |
| 30 | DELTA_CAP | 0.5169 | 411 | 0.4094 | True | 255 | 0.3068 | True |
| 30 | TOP_CAP | 1.2317 | 411 | 1.0624 | True | 255 | 0.8537 | True |
| 30 | MVRV | 0.0182 | 411 | 0.0164 | True | 255 | 0.0031 | True |
| 30 | MVRV_Z | 0.0133 | 411 | 0.0074 | True | 255 | -0.0025 | False |
| 30 | PUELL | -0.0051 | 411 | -0.0058 | True | 255 | -0.0051 | True |
| 30 | HASH_RIBBONS | 0.0066 | 411 | 0.0031 | True | 255 | 0.0003 | True |
| 30 | FEAR_GREED | 0.0050 | 370 | 0.0050 | True | 255 | -0.0162 | False |
| 30 | M2 | -0.0057 | 411 | -0.0039 | True | 255 | -0.0115 | True |
| 30 | RSI_14 | -0.0258 | 411 | -0.0245 | True | 255 | -0.0247 | True |
| 30 | DVOL | -0.0434 | 255 | -0.0434 | True | 255 | -0.0434 | True |
| 30 | R1 | -0.0009 | 39 | 0.0120 | False | 25 | 0.0027 | False |
| 30 | R2 | -0.1119 | 39 | -0.1009 | True | 25 | -0.1114 | True |
| 30 | S2F_463D | 0.7992 | 411 | 0.8426 | True | 255 | 1.0715 | True |
| 30 | S2FX | 4.7581 | 342 | 4.7581 | True | 255 | 5.6876 | True |
| 30 | HALVING_GEOMEAN | 1.2363 | 386 | 1.1366 | True | 246 | 1.2422 | True |
| 30 | MVRV_EXTREME_BANDS | 0.1511 | 411 | 0.1019 | True | 255 | 0.0387 | True |
| 30 | AVG_PRICE | 0.5948 | 411 | 0.6061 | True | 255 | 0.6502 | True |
| 30 | INVESTOR_PRICE | 0.3680 | 411 | 0.2902 | True | 255 | 0.1989 | True |
| 30 | MA2Y_MULT | 0.2404 | 411 | 0.1582 | True | 255 | 0.0871 | True |
| 30 | AHR999 | -0.0100 | 411 | -0.0077 | True | 255 | -0.0018 | True |
| 30 | PI_CYCLE | -0.0060 | 411 | -0.0073 | True | 255 | -0.0037 | True |
| 30 | PI_CYCLE_BOTTOM | 0.0002 | 411 | -0.0012 | False | 255 | -0.0065 | False |
| 30 | BPT_BANDS | 0.0162 | 411 | -0.0041 | False | 255 | -0.0067 | False |
| 30 | EUTHYMIA | -0.0103 | 411 | -0.0116 | True | 255 | -0.0108 | True |
| 30 | MACD_12_26_9 | -0.0064 | 411 | -0.0072 | True | 255 | -0.0073 | True |
| 30 | BOLLINGER_PB | -0.0205 | 411 | -0.0189 | True | 255 | -0.0197 | True |
| 30 | MA_50_200 | -0.0009 | 411 | -0.0022 | True | 255 | -0.0036 | True |
| 30 | GARCH_11_T | -0.0281 | 411 | -0.0320 | True | 255 | -0.0314 | True |
| 30 | TSMOM | -0.0087 | 411 | -0.0121 | True | 255 | -0.0141 | True |
| 30 | NVT_SIGNAL | 0.0079 | 411 | -0.0019 | False | 255 | -0.0070 | False |
| 365 | C_LINE | 0.0697 | 363 | 0.0850 | True | 207 | 0.0656 | True |
| 365 | B_LINE | 0.0470 | 363 | 0.0557 | True | 207 | 0.0360 | True |
| 365 | CYCLE_REPEAT | 0.1229 | 363 | 0.1402 | True | 207 | 0.1099 | True |
| 365 | PLANC_T1 | 0.0799 | 363 | 0.0855 | True | 207 | 0.0605 | True |
| 365 | PLANC_T3 | 0.0659 | 363 | 0.0593 | True | 207 | 0.0706 | True |
| 365 | PLANC_T4 | 0.0485 | 363 | 0.0450 | True | 207 | 0.0552 | True |
| 365 | SANTOSTASI_QUANTILE_GH | 0.0799 | 363 | 0.0855 | True | 207 | 0.0605 | True |
| 365 | SANTOSTASI_PL | 0.0541 | 98 | 0.0541 | True | 98 | 0.0541 | True |
| 365 | DACOINMINSTER | 0.0349 | 363 | 0.0220 | True | 207 | 0.0167 | True |
| 365 | BURGER_CORRIDOR | 0.0977 | 328 | 0.0977 | True | 207 | 0.1098 | True |
| 365 | LPPL_PERRENOD_M1A | 0.1420 | 363 | 0.1157 | True | 207 | 0.0971 | True |
| 365 | LPPL_PERRENOD_M1C | 0.2353 | 363 | 0.2375 | True | 207 | 0.1893 | True |
| 365 | BAQUERO_ORIGIN_SHIFT | 0.1006 | 363 | 0.1222 | True | 207 | 0.1403 | True |
| 365 | LOGGROWTH_GENERIC | 0.0956 | 363 | 0.0688 | True | 207 | 0.0825 | True |
| 365 | S2F_PLANB | 0.3108 | 363 | 0.3907 | True | 207 | 0.5507 | True |
| 365 | S2F_PLANB_FIXED | 0.3278 | 352 | 0.3278 | True | 207 | 0.4718 | True |
| 365 | S2I | 0.2838 | 363 | 0.4110 | True | 207 | 0.5403 | True |
| 365 | RAINBOW_2014 | 0.6224 | 363 | 0.6928 | True | 207 | 0.8199 | True |
| 365 | METCALFE_ADDR | 0.7480 | 363 | 0.8346 | True | 207 | 0.9289 | True |
| 365 | MULTI_SIGMOID | 0.2107 | 363 | 0.1830 | True | 207 | 0.1679 | True |
| 365 | REALIZED_PRICE | 0.2966 | 363 | 0.2578 | True | 207 | 0.2215 | True |
| 365 | MA200W | 0.1803 | 363 | 0.1550 | True | 207 | 0.1294 | True |
| 365 | MA4Y | 0.1685 | 363 | 0.1556 | True | 207 | 0.1114 | True |
| 365 | MAYER | 0.2980 | 363 | 0.2825 | True | 207 | 0.2563 | True |
| 365 | GOLDEN_RATIO | 0.3414 | 363 | 0.2972 | True | 207 | 0.2896 | True |
| 365 | THERMOCAP | 1.0424 | 363 | 1.0573 | True | 207 | 1.1103 | True |
| 365 | DELTA_CAP | 0.4232 | 363 | 0.4082 | True | 207 | 0.3741 | True |
| 365 | TOP_CAP | 0.6997 | 363 | 0.7299 | True | 207 | 0.8338 | True |
| 365 | MVRV | 0.0275 | 363 | 0.0105 | True | 207 | 0.0096 | True |
| 365 | MVRV_Z | 0.0176 | 363 | 0.0094 | True | 207 | 0.0067 | True |
| 365 | PUELL | 0.0030 | 363 | 0.0048 | True | 207 | 0.0133 | True |
| 365 | HASH_RIBBONS | 0.0370 | 363 | 0.0371 | True | 207 | 0.0382 | True |
| 365 | FEAR_GREED | 0.0068 | 307 | 0.0068 | True | 207 | 0.0143 | True |
| 365 | M2 | 0.0234 | 363 | 0.0025 | True | 207 | 0.0023 | True |
| 365 | RSI_14 | 0.0107 | 363 | 0.0066 | True | 207 | -0.0059 | False |
| 365 | R1 | 0.1844 | 39 | 0.1840 | True | 25 | 0.1147 | True |
| 365 | R2 | 0.0290 | 39 | 0.0466 | True | 25 | 0.0704 | True |
| 365 | S2F_463D | 0.3299 | 363 | 0.4339 | True | 207 | 0.5392 | True |
| 365 | S2FX | 1.0697 | 294 | 1.0697 | True | 207 | 1.2364 | True |
| 365 | HALVING_GEOMEAN | 0.5535 | 242 | 0.6427 | True | 150 | 0.7436 | True |
| 365 | MVRV_EXTREME_BANDS | 0.2203 | 363 | 0.1775 | True | 207 | 0.1618 | True |
| 365 | AVG_PRICE | 0.5786 | 363 | 0.5807 | True | 207 | 0.5241 | True |
| 365 | INVESTOR_PRICE | 0.3390 | 363 | 0.3107 | True | 207 | 0.2591 | True |
| 365 | MA2Y_MULT | 0.2558 | 363 | 0.2466 | True | 207 | 0.2492 | True |
| 365 | AHR999 | 0.0025 | 363 | -0.0062 | False | 207 | 0.0161 | True |
| 365 | PI_CYCLE | 0.0039 | 363 | 0.0053 | True | 207 | 0.0018 | True |
| 365 | PI_CYCLE_BOTTOM | 0.0021 | 363 | 0.0059 | True | 207 | 0.0011 | True |
| 365 | BPT_BANDS | 0.0458 | 363 | 0.0242 | True | 207 | 0.0068 | True |
| 365 | EUTHYMIA | 0.0763 | 363 | 0.0673 | True | 207 | 0.0833 | True |
| 365 | MACD_12_26_9 | 0.0001 | 363 | -0.0001 | False | 207 | 0.0057 | True |
| 365 | BOLLINGER_PB | 0.0125 | 363 | 0.0024 | True | 207 | -0.0017 | False |
| 365 | MA_50_200 | 0.0098 | 363 | 0.0111 | True | 207 | 0.0041 | True |
| 365 | GARCH_11_T | 0.1457 | 363 | 0.1490 | True | 207 | 0.0611 | True |
| 365 | TSMOM | 0.2530 | 363 | 0.2085 | True | 207 | 0.1437 | True |
| 365 | NVT_SIGNAL | 0.0029 | 363 | -0.0020 | False | 207 | 0.0010 | True |
| 3652 | C_LINE | 0.2708 | 0 | - | - | 0 | - | - |
| 3652 | B_LINE | 0.0000 | 0 | - | - | 0 | - | - |
| 3652 | PLANC_T1 | 0.3488 | 0 | - | - | 0 | - | - |
| 3652 | PLANC_T3 | 0.1216 | 0 | - | - | 0 | - | - |
| 3652 | PLANC_T4 | -0.0203 | 0 | - | - | 0 | - | - |
| 3652 | SANTOSTASI_QUANTILE_GH | 0.3488 | 0 | - | - | 0 | - | - |
| 3652 | DACOINMINSTER | -0.0509 | 0 | - | - | 0 | - | - |
| 3652 | LPPL_PERRENOD_M1A | -0.0918 | 0 | - | - | 0 | - | - |
| 3652 | LPPL_PERRENOD_M1C | 0.0002 | 0 | - | - | 0 | - | - |
| 3652 | BAQUERO_ORIGIN_SHIFT | 0.6726 | 0 | - | - | 0 | - | - |
| 3652 | LOGGROWTH_GENERIC | 1.8030 | 0 | - | - | 0 | - | - |
| 3652 | S2F_PLANB | 1.9492 | 0 | - | - | 0 | - | - |
| 3652 | S2I | 1.8895 | 0 | - | - | 0 | - | - |
| 3652 | RAINBOW_2014 | 0.7953 | 0 | - | - | 0 | - | - |
| 3652 | METCALFE_ADDR | 2.2512 | 0 | - | - | 0 | - | - |
| 3652 | MULTI_SIGMOID | 2.1109 | 0 | - | - | 0 | - | - |
| 3652 | S2F_463D | 2.2052 | 0 | - | - | 0 | - | - |
| 3652 | GARCH_11_T | 0.3091 | 0 | - | - | 0 | - | - |
| 7 | C_LINE | 0.8429 | 414 | 0.7195 | True | 258 | 0.5396 | True |
| 7 | B_LINE | 0.8144 | 414 | 0.6917 | True | 258 | 0.4850 | True |
| 7 | CYCLE_REPEAT | 0.1727 | 414 | 0.1420 | True | 258 | 0.1138 | True |
| 7 | PLANC_T1 | 0.7890 | 414 | 0.6490 | True | 258 | 0.5506 | True |
| 7 | PLANC_T3 | 0.7419 | 414 | 0.6025 | True | 258 | 0.4919 | True |
| 7 | PLANC_T4 | 0.6573 | 414 | 0.5845 | True | 258 | 0.5081 | True |
| 7 | PLANC_PERCENTILE | 0.5541 | 2 | 0.5541 | True | 2 | 0.5541 | True |
| 7 | SANTOSTASI_QUANTILE_GH | 0.7890 | 414 | 0.6490 | True | 258 | 0.5506 | True |
| 7 | SANTOSTASI_PL | 0.5154 | 149 | 0.5154 | True | 149 | 0.5154 | True |
| 7 | DACOINMINSTER | 0.6525 | 414 | 0.6048 | True | 258 | 0.4560 | True |
| 7 | BURGER_CORRIDOR | 0.7298 | 379 | 0.7298 | True | 258 | 0.6716 | True |
| 7 | LPPL_PERRENOD_M1A | 0.9857 | 414 | 1.0690 | True | 258 | 0.5436 | True |
| 7 | LPPL_PERRENOD_M1C | 0.7670 | 414 | 0.8448 | True | 258 | 0.4690 | True |
| 7 | BAQUERO_ORIGIN_SHIFT | 0.8847 | 414 | 0.7539 | True | 258 | 0.5932 | True |
| 7 | LOGGROWTH_GENERIC | 0.6954 | 414 | 0.6036 | True | 258 | 0.4802 | True |
| 7 | S2F_PLANB | 0.9550 | 414 | 0.9684 | True | 258 | 1.1673 | True |
| 7 | S2F_PLANB_FIXED | 2.0078 | 403 | 2.0078 | True | 258 | 2.8933 | True |
| 7 | S2I | 1.1004 | 414 | 1.1128 | True | 258 | 1.3773 | True |
| 7 | RAINBOW_2014 | 1.6899 | 414 | 1.6497 | True | 258 | 1.7883 | True |
| 7 | METCALFE_ADDR | 2.8496 | 414 | 3.1078 | True | 258 | 3.6525 | True |
| 7 | MONSTER_BITCOIN_COM | 1.2121 | 2 | 1.2121 | True | 2 | 1.2121 | True |
| 7 | MONSTER_FAIRPRICE | 1.7415 | 2 | 1.7415 | True | 2 | 1.7415 | True |
| 7 | MULTI_SIGMOID | 0.7449 | 414 | 0.8052 | True | 258 | 0.5399 | True |
| 7 | REALIZED_PRICE | 0.2497 | 414 | 0.2144 | True | 258 | 0.1763 | True |
| 7 | MA200W | 0.2725 | 414 | 0.2470 | True | 258 | 0.2270 | True |
| 7 | MA4Y | 0.2696 | 414 | 0.2562 | True | 258 | 0.2455 | True |
| 7 | MAYER | 0.0509 | 414 | 0.0368 | True | 258 | 0.0242 | True |
| 7 | GOLDEN_RATIO | 0.0930 | 414 | 0.0764 | True | 258 | 0.0563 | True |
| 7 | THERMOCAP | 1.3057 | 414 | 1.3021 | True | 258 | 1.4007 | True |
| 7 | DELTA_CAP | 0.6116 | 414 | 0.5284 | True | 258 | 0.4236 | True |
| 7 | TOP_CAP | 1.4387 | 414 | 1.2363 | True | 258 | 0.9939 | True |
| 7 | MVRV | 0.0047 | 414 | 0.0033 | True | 258 | 0.0024 | True |
| 7 | MVRV_Z | 0.0051 | 414 | 0.0024 | True | 258 | 0.0001 | True |
| 7 | PUELL | -0.0001 | 414 | -0.0009 | True | 258 | -0.0017 | True |
| 7 | HASH_RIBBONS | 0.0013 | 414 | 0.0005 | True | 258 | -0.0002 | False |
| 7 | FEAR_GREED | -0.0001 | 380 | -0.0001 | True | 258 | -0.0014 | True |
| 7 | M2 | 0.0065 | 414 | 0.0069 | True | 258 | 0.0016 | True |
| 7 | RSI_14 | 0.0043 | 414 | 0.0017 | True | 258 | 0.0026 | True |
| 7 | DVOL | -0.0015 | 258 | -0.0015 | True | 258 | -0.0015 | True |
| 7 | R1 | -0.0085 | 40 | -0.0098 | True | 26 | -0.0117 | True |
| 7 | R2 | -0.0126 | 40 | -0.0147 | True | 26 | -0.0156 | True |
| 7 | S2F_463D | 0.9799 | 414 | 0.9992 | True | 258 | 1.1893 | True |
| 7 | S2FX | 4.8082 | 345 | 4.8082 | True | 258 | 5.7149 | True |
| 7 | HALVING_GEOMEAN | 1.3610 | 395 | 1.2696 | True | 252 | 1.4066 | True |
| 7 | MVRV_EXTREME_BANDS | 0.3173 | 414 | 0.2600 | True | 258 | 0.1781 | True |
| 7 | AVG_PRICE | 0.7747 | 414 | 0.7735 | True | 258 | 0.8459 | True |
| 7 | INVESTOR_PRICE | 0.4740 | 414 | 0.4043 | True | 258 | 0.2996 | True |
| 7 | MA2Y_MULT | 0.3735 | 414 | 0.3035 | True | 258 | 0.1986 | True |
| 7 | AHR999 | 0.0011 | 414 | -0.0002 | False | 258 | -0.0006 | False |
| 7 | PI_CYCLE | 0.0002 | 414 | 0.0001 | True | 258 | 0.0000 | True |
| 7 | PI_CYCLE_BOTTOM | 0.0011 | 414 | 0.0005 | True | 258 | -0.0012 | False |
| 7 | BPT_BANDS | 0.0003 | 414 | -0.0011 | False | 258 | -0.0018 | False |
| 7 | EUTHYMIA | 0.0028 | 414 | 0.0009 | True | 258 | 0.0003 | True |
| 7 | MACD_12_26_9 | -0.0008 | 414 | -0.0010 | True | 258 | -0.0003 | True |
| 7 | BOLLINGER_PB | 0.0029 | 414 | 0.0015 | True | 258 | 0.0037 | True |
| 7 | MA_50_200 | -0.0009 | 414 | -0.0011 | True | 258 | -0.0014 | True |
| 7 | GARCH_11_T | 0.0027 | 414 | -0.0028 | False | 258 | -0.0037 | False |
| 7 | TSMOM | 0.0025 | 414 | 0.0006 | True | 258 | -0.0004 | False |
| 7 | NVT_SIGNAL | 0.0059 | 414 | 0.0032 | True | 258 | 0.0033 | True |
| 90 | C_LINE | 0.2935 | 403 | 0.2401 | True | 247 | 0.1692 | True |
| 90 | B_LINE | 0.2548 | 403 | 0.2102 | True | 247 | 0.1375 | True |
| 90 | CYCLE_REPEAT | 0.3606 | 403 | 0.2439 | True | 247 | 0.1771 | True |
| 90 | PLANC_T1 | 0.3064 | 403 | 0.2484 | True | 247 | 0.2023 | True |
| 90 | PLANC_T3 | 0.2653 | 403 | 0.2076 | True | 247 | 0.1514 | True |
| 90 | PLANC_T4 | 0.1463 | 403 | 0.1377 | True | 247 | 0.1628 | True |
| 90 | SANTOSTASI_QUANTILE_GH | 0.3064 | 403 | 0.2484 | True | 247 | 0.2023 | True |
| 90 | SANTOSTASI_PL | 0.2495 | 138 | 0.2495 | True | 138 | 0.2495 | True |
| 90 | DACOINMINSTER | 0.0272 | 403 | 0.0549 | True | 247 | 0.0256 | True |
| 90 | BURGER_CORRIDOR | 0.2285 | 368 | 0.2285 | True | 247 | 0.3002 | True |
| 90 | LPPL_PERRENOD_M1A | 0.4862 | 403 | 0.5070 | True | 247 | 0.3151 | True |
| 90 | LPPL_PERRENOD_M1C | 0.4926 | 403 | 0.4967 | True | 247 | 0.3492 | True |
| 90 | BAQUERO_ORIGIN_SHIFT | 0.3390 | 403 | 0.2771 | True | 247 | 0.2191 | True |
| 90 | LOGGROWTH_GENERIC | 0.4207 | 403 | 0.3533 | True | 247 | 0.2253 | True |
| 90 | S2F_PLANB | 0.4872 | 403 | 0.5226 | True | 247 | 0.8344 | True |
| 90 | S2F_PLANB_FIXED | 1.7747 | 392 | 1.7747 | True | 247 | 2.9104 | True |
| 90 | S2I | 0.6184 | 403 | 0.6594 | True | 247 | 1.0315 | True |
| 90 | RAINBOW_2014 | 1.1225 | 403 | 1.1766 | True | 247 | 1.5502 | True |
| 90 | METCALFE_ADDR | 1.8147 | 403 | 2.2449 | True | 247 | 2.8425 | True |
| 90 | MULTI_SIGMOID | 0.4019 | 403 | 0.3649 | True | 247 | 0.2394 | True |
| 90 | REALIZED_PRICE | 0.1698 | 403 | 0.1345 | True | 247 | 0.0812 | True |
| 90 | MA200W | 0.1229 | 403 | 0.0491 | True | 247 | -0.0023 | False |
| 90 | MA4Y | 0.1309 | 403 | 0.0540 | True | 247 | 0.0007 | True |
| 90 | MAYER | 0.1491 | 403 | 0.1172 | True | 247 | 0.0765 | True |
| 90 | GOLDEN_RATIO | 0.1344 | 403 | 0.0992 | True | 247 | 0.0812 | True |
| 90 | THERMOCAP | 0.9733 | 403 | 0.9950 | True | 247 | 1.0616 | True |
| 90 | DELTA_CAP | 0.5231 | 403 | 0.4260 | True | 247 | 0.3152 | True |
| 90 | TOP_CAP | 0.9195 | 403 | 0.7687 | True | 247 | 0.6614 | True |
| 90 | MVRV | 0.0580 | 403 | 0.0563 | True | 247 | 0.0281 | True |
| 90 | MVRV_Z | 0.0346 | 403 | 0.0260 | True | 247 | 0.0088 | True |
| 90 | PUELL | 0.0243 | 403 | 0.0038 | True | 247 | 0.0071 | True |
| 90 | HASH_RIBBONS | 0.0088 | 403 | 0.0043 | True | 247 | -0.0002 | False |
| 90 | FEAR_GREED | -0.0051 | 345 | -0.0051 | True | 247 | -0.0880 | True |
| 90 | M2 | 0.0182 | 403 | 0.0290 | True | 247 | -0.0024 | False |
| 90 | RSI_14 | -0.0329 | 403 | -0.0175 | True | 247 | 0.0001 | False |
| 90 | DVOL | -0.1091 | 247 | -0.1091 | True | 247 | -0.1091 | True |
| 90 | R1 | 0.0400 | 39 | 0.1316 | True | 25 | -0.0846 | False |
| 90 | R2 | -0.2466 | 39 | -0.1813 | True | 25 | -0.2042 | True |
| 90 | S2F_463D | 0.4783 | 403 | 0.5745 | True | 247 | 0.8973 | True |
| 90 | S2FX | 4.6009 | 334 | 4.6009 | True | 247 | 5.7234 | True |
| 90 | HALVING_GEOMEAN | 0.9820 | 360 | 0.8180 | True | 229 | 0.9394 | True |
| 90 | MVRV_EXTREME_BANDS | 0.0249 | 403 | 0.0062 | True | 247 | -0.0590 | False |
| 90 | AVG_PRICE | 0.4382 | 403 | 0.4337 | True | 247 | 0.4063 | True |
| 90 | INVESTOR_PRICE | 0.3865 | 403 | 0.3007 | True | 247 | 0.2086 | True |
| 90 | MA2Y_MULT | 0.1183 | 403 | 0.0904 | True | 247 | 0.0588 | True |
| 90 | AHR999 | -0.0611 | 403 | -0.0508 | True | 247 | -0.0420 | True |
| 90 | PI_CYCLE | 0.0177 | 403 | 0.0007 | True | 247 | -0.0066 | False |
| 90 | PI_CYCLE_BOTTOM | -0.0420 | 403 | -0.0180 | True | 247 | -0.0338 | True |
| 90 | BPT_BANDS | 0.1114 | 403 | 0.0121 | True | 247 | -0.0091 | False |
| 90 | EUTHYMIA | -0.0361 | 403 | -0.0205 | True | 247 | -0.0438 | True |
| 90 | MACD_12_26_9 | -0.0090 | 403 | -0.0078 | True | 247 | -0.0010 | True |
| 90 | BOLLINGER_PB | -0.0423 | 403 | -0.0319 | True | 247 | -0.0108 | True |
| 90 | MA_50_200 | 0.0047 | 403 | 0.0017 | True | 247 | -0.0048 | False |
| 90 | GARCH_11_T | -0.1021 | 403 | -0.1046 | True | 247 | -0.1160 | True |
| 90 | TSMOM | -0.0063 | 403 | -0.0074 | True | 247 | -0.0317 | True |
| 90 | NVT_SIGNAL | 0.0359 | 403 | 0.0031 | True | 247 | -0.0093 | False |
