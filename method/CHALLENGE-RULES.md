# Challenge rules

**Version 1.2 · Last updated December 21, 2026**

These rules decide when a challenger replaces the page's method at a length from 1 day to 1 year. They apply from December 21, 2026. The first rival tests ran under `zoo/PROTOCOL.md` (version 1.0), and those results stand as published.

## To replace the page's method
All of these must hold at that length:

1. **A rule anyone can rebuild.** Either a published formula that reproduces a figure its own source published, or a fixed rule on public data, written out in full. List every version you tried on this price history, including any you scored in private before you registered.
2. **Free to show.** The data and terms allow a free public page to use the forecast.
3. **A better score** than the page's method on the weekly tests from July 10, 2016. From 1 day to 3 months the score is the average 80% interval score. At 6 months and 1 year it is the typical miss, the median of |log10 error|. If its data start later, both are compared on its own dates. The shared dates must cover at least 8 separate stretches (test dates ÷ the block length in PROTOCOL.md).
4. **More than luck.** p < 0.0083 in the test in `challenge_gate.py`. That is 0.05 shared across the six lengths. Every version listed under rule 1 goes into the test: `python3 challenge_gate.py <ID> +<other version> +<other version>`. Where a version has no forecast on a date, the page's own score stands in.
5. **It lasts.** The score is also better on tests from January 6, 2019. If the data start after that date, use the later half of its tests. From 1 day to 3 months, it is better on all seven weekday starts too.
6. **An honest range.** From 1 day to 3 months, the 80% range held in 75% to 85% of the tests, averaged over the seven weekday starts.
7. **Registered first.** Its registration line was public before its scoring run.

If several pass, the lowest score on the dates they share wins. A new method goes live at the next data refresh. 5 and 10 years stay undecided until there are at least 8 separate stretches.

This bar is higher than the one the page's own methods passed. They were picked first, under earlier rules. A challenger can keep trying on the same price history, so it has to clear more. The method adopted at 1 month and 3 months on December 21, 2026 meets rules 3 to 6 and fails rule 7 (`UPDATE-2026-12-21.md`).

## Why version 1.0's bar was replaced
Its luck test let rivals that score far worse drown out a real improvement. At 1 day, 1 week and 1 year, even a perfect forecast would have failed. The new test puts every rival on the same scale and leaves out those too far behind to matter.

## Proof that a good model can pass the luck test
These checks cover rule 4 alone. They don't apply the later dates, the weekday starts or the 75% to 85% band.

`python3 challenge_gate.py` adds made-up challengers to the real pool of rivals. A perfect forecast and one that is 15% better on every date pass at all six lengths (p of 0.0005 or less). A copy of the page's method fails at all six (p = 1).

Real test dates overlap, so `python3 challenge_gate.py --sim` also simulates overlapping tests, 300 times per length:

| length | no better, passes by luck | 15% better, passes | 30% better, passes | 50% better, passes |
|---|---|---|---|---|
| 1 month | 0.0% | 66% | 100% | 100% |
| 3 months | 0.3% | 19% | 91% | 100% |
| 1 year | 1.3% | 6% | 18% | 50% |

So a lucky model rarely gets through, and at 1 year only a much better model can prove itself yet. Bitcoin has about eight separate years in these tests.

## Where the first rivals stand under these rules
| length | rival | p | outcome |
|---|---|---|---|
| 1 day | DVOL | 0.1375 | not more than luck |
| 1 day | EUTHYMIA | 0.1590 | not more than luck |
| 1 week | DVOL | 0.3510 | not more than luck |
| 1 month | DVOL | 0.1215 | not more than luck; data terms bar publication |
| 3 months | DVOL | 0.3320 | not more than luck; data terms bar publication |

No other rival that counts has a better score at these lengths. DVOL's data come from an exchange whose membership terms (clause 2.10, read December 21, 2026) limit market and derived data to personal use without its written approval.

At 1 month and 3 months the comparison is with the method adopted on December 21, 2026 (`UPDATE-2026-12-21.md`).
