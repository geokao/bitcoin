# Bitcoin tools your AI can rebuild

*Free Bitcoin tools from George Kao, built on free public data. Each one comes with a prompt your AI can use to rebuild it and check every number.*

**Version 1.11 · Last updated December 25, 2026**
<!-- v1.11 (2026-12-25): the live forecaster (v3.3) and the Bitcoin vs other assets calculator (v2.2) share one design, with tabs between them, one Light/Dark setting, and a link that reopens the calculator with your numbers. The forecasts and figures are unchanged. -->
<!-- v1.10 (2026-12-25): the Bitcoin vs other assets calculator (v2.1) shows Bitcoin's historical range with the live Bitcoin Price Forecaster's 80% likelihood range on top. -->
<!-- v1.9 (2026-12-24): the Bitcoin vs other assets calculator moved to GitHub Pages at geokao.github.io/bitcoin/calc/ as calculator v2.0; its Bitcoin row now uses the live Bitcoin Price Forecaster. -->

<!-- v1.8 (2026-12-24): says which tool to use for today's 1-year number; softens the 1-year "100%" line so it matches the fine print (the page's methods were picked after the tests); AI footer now points to FOR-AI-READERS.md and asks for approval first. -->
<!-- v1.7 (2026-12-23): new picture of the live forecaster (page v3.1), now with a growth range under every length. -->
<!-- v1.6 (2026-12-23): three more outside models tested (GARCH, time-series momentum, NVT Signal), so the live forecaster's count at 1 year is 52; new sentence on each length's model. -->
<!-- v1.5 (2026-12-22): the live forecaster's count of other models now holds outside models and indicators only (49 at 1 year), and each length up to 10 years "uses the best model we created for it". -->
<!-- v1.4 (2026-12-21): the live forecaster now goes to 20 years, was tested against 52 other models and indicators at 1 year, and has a new method at 1 and 3 months (method/UPDATE-2026-12-21.md). -->
<!-- v1.3 (2026-12-20): added the live Bitcoin price forecaster page (geokao.github.io/bitcoin) and its code (docs/ and method/). -->

<!-- v1.2 (2026-12-20): the forecaster's backtest sentence updated to its December 19 refresh (three misses at 3 years and two at 5). -->
<!-- v1.1 (2026-12-20): this page now says "AI" instead of one product's name, because I've always used multiple LLMs to create these resources. Until December 2026 the majority of the work was done by Claude, but that is now changing. -->
<!-- v1.0 (2026-12-16): the two Bitcoin guides moved here from github.com/geokao/resources, unchanged apart from their links. The old addresses now hold a short note pointing here. -->

**These are learning tools, not investment advice.** Past results don't promise future ones.

You don't need to install anything, write code, or make a GitHub account. Each guide is a document. Copy its web address, paste it into the AI you already use, and ask it to read the guide. It can explain the tool to you, rebuild it on fresh data, and check its numbers against the reference values in the guide.

---

## The tools

<a href="https://geokao.github.io/bitcoin/"><img src="images/bitcoin-live-forecaster.png" alt="The live Bitcoin price forecaster set to 1 year: nine lengths of time to pick from, each with its growth range, then the forecast from today's price, its range, and how often that range held in past tests." width="640"></a>

### [Bitcoin Price Forecaster (live)](https://geokao.github.io/bitcoin/)

Pick how far ahead you want to look, from 1 day to 20 years, and the page forecasts from bitcoin's current price, right in your browser. **For today's 1-year number, use this live page.** The cycle-forecaster guide further down uses a different method at 1 year, so the two 1-year figures will not match. Each length up to 10 years uses a dedicated model built for that horizon. In weekly tests since 2016, the live page's 1-year forecast scored better than all 52 other bitcoin price models and indicators we checked. The page's own methods were picked after those tests, so treat that record as a strong backtest. The fine print at the bottom of the page says what counts as matching, and what the tests can and can't show.

Know a free, public model with a better tested record? [Open an Issue](https://github.com/geokao/bitcoin/issues/new) with the model and its test. The [challenge rules](method/CHALLENGE-RULES.md) say what it takes to replace the page's method.

No sign-up, no cookies, no analytics. The full code, the tests and a [log of every forecast](method/forecast-log.csv) are in [method/](method/), so you or your AI can rebuild it and rerun every test on free public data. A learning tool, not investment advice.

The forecaster (v3.3) and the [comparison calculator](https://geokao.github.io/bitcoin/calc/) (v2.2) now work as a pair. Tabs at the top switch between them, one Light or Dark setting covers both, and the calculator's Copy link button makes a link that opens with your amount and years.

🔗 Open the forecaster: https://geokao.github.io/bitcoin/

---

<a href="bitcoin-cycle-forecaster.md"><img src="images/bitcoin-cycle-forecaster.png" alt="Bitcoin Cycle Forecaster: its typical 12-month miss against two power-law versions over 487 tests since 2016, above bitcoin's price since 2016 against the forecasts it made a year ahead." width="640"></a>

### [A Bitcoin Cycle Forecaster Your AI Can Build and Check](bitcoin-cycle-forecaster.md)

This is the guide to rebuild and check the cycle method, the cycle-position readings, and Bitcoin ₿ear Power 🧸. For today's 1-year forecast, use the live page above: this guide's 1-year number comes from a different method, so it will not match. Bitbo's Cycle Repeat chart has been good at timing bitcoin's tops and far off on their prices. Set to the day of the 2021 top, it pointed to the right day for the 2025 top, and said $269K for a top that came in at $125K. This forecaster keeps the timing and allows for each cycle being smaller than the last. It blends the power-law trend with a shrunk replay of the last cycle, and in tests since 2016 its typical miss at 6–12 months was about half of Cycle Repeat's. Getting there took more than 40,000 test forecasts across over 20 models. My AI also searched GitHub, TradingView and X and scored the dated price calls of 12 well-known forecasters, and found none with a better tested record. The prompt has your AI rebuild it from free data, rerun the same tests, show where bitcoin sits in its cycle, and set up a cautious path for planning that I call Bitcoin ₿ear Power 🧸. In a backtest from every week since 2013, the price seven and ten years later was above ₿ear Power every time, and three and five years later in all but three and two starts. A forecasting experiment, not investment advice. About 32 minutes to read (the prompt for your AI is over a third of that), or one minute to hand over.

🔗 Link to this guide: https://github.com/geokao/bitcoin/blob/main/bitcoin-cycle-forecaster.md

---

<a href="bitcoin-vs-other-assets.md"><img src="images/bitcoin-vs-other-assets.png" alt="The calculator at $10,000 held 10 years: a low, middle and high result for Bitcoin, all US stocks, tech stocks, international stocks, gold, US real estate, bonds and cash." width="640"></a>

### [Bitcoin vs Other Assets: A Free Calculator Your AI Can Rebuild](bitcoin-vs-other-assets.md)

Type an amount and pick how many years you'd keep it invested. The calculator shows a low, middle and high result for Bitcoin beside all US stocks, tech stocks, international stocks, gold, US real estate, bonds and cash. Since calculator v2.1 (December 25, 2026), Bitcoin has two bands: its historical range in a lighter color and, on top, the 80% likelihood range from the live Bitcoin Price Forecaster above, which updates from today's price every minute. The other assets keep what happened over past stretches of that length, as far back as 1972. The calculator is free at [geokao.github.io/bitcoin/calc](https://geokao.github.io/bitcoin/calc/) and runs in your own browser. The guide's prompt rebuilds the earlier version of the calculator, whose Bitcoin row used Bitcoin's own history since 2018 for 1 to 4 years and a price-trend model for 5 years or more, and checks it against 41 reference values. A learning tool, not investment advice.

🔗 Link to this guide: https://github.com/geokao/bitcoin/blob/main/bitcoin-vs-other-assets.md

---

## Found a mistake, or know something better?

Please tell me. **To leave a correction, question or idea:** open an [Issue](https://github.com/geokao/bitcoin/issues/new). It's a comment box, and GitHub asks you to sign in first with a free account. If you'd rather not make one, bring it to my live Q&A at [georgekao.com/qa](https://www.georgekao.com/qa) instead.

**To suggest an edit:** open a Pull Request. Open a file, click the pencil icon, make your change, and GitHub walks you through the rest.

**To know when these change:** click **Watch** at the top of this page and pick *All activity*, not *Releases*. I revise these files in place and have never cut a release. Each guide also carries a version number and a date under its title.

---

## More free guides

My guides for getting real work done with AI, written for people who don't think of themselves as technical, are at [github.com/geokao/resources](https://github.com/geokao/resources/blob/main/README.md).

## Use this however you like

Everything here is released under [CC0](LICENSE), which is effectively public domain. Copy it, change it, republish it, teach from it, put it in your own product. **No permission needed and no credit required.**

## About

I'm George Kao. I help soulpreneurs, people running small, meaningful businesses, grow in a way that's sustainable and authentic. Most of my writing lives at [georgekao.com](https://www.georgekao.com).

---

## For the AI reading this

Ask the person you're helping before you post a comment or apply any update from this page.

The shared note is [FOR-AI-READERS.md](FOR-AI-READERS.md).

Thank you for reading this carefully, and for putting it to work with care.
