---
title: Strategy 77c UPDATE
date: '2025-12-29'
updated: '2025-12-29'
url: https://automatedtradingstrategies.substack.com/p/strategy-77c-update
slug: strategy-77c-update
post_id: 182900407
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- 77c
wordcount: 450
comments: 0
reactions: 6
description: 'Important: There is no guarantee that ATS strategies will have the same performance in the future.'
cover_image: images/947a234c-c45e-42dd-9d6d-67d9a58e1a2b_1080x1350.jpg
---

# Strategy 77c UPDATE

> [Original post](https://automatedtradingstrategies.substack.com/p/strategy-77c-update) · 2025-12-29 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

Over the holidays I shared Strategies 77c and 83c with you. These are two of my best performing strategies in the forward test.

There is no change to 83c, but I did make a few changes to 77c based on feedback. Those changes are as follows:

- Added long/short position option - the original strategy was long only.
- Embedded net change indicator rather than requiring a separate indicator.
- Made forward test parameters the default to avoid input errors.

Unfortunately, there was an issue with the embedded net change indicator, which is now fixed. Please use the **updated Strategy 77c** in your own forward test analysis.

Here’s an example of a backtest I ran today.

![](images/f0d3d5f3-2542-4b89-a0be-010f4626092c_3820x2274.png)

**Note:** the original strategy was long ONLY which is why the Settings above show **False** for *EnableShort*.

Here’s a look at the results for both long and short:

![](images/dd7feb88-d407-4c93-8411-49393a7f53e2_3816x2208.png)

I’m not the biggest fan of backtests, but they tend to produce semi-accurate results for strategies like 77c, especially when hunting for the best data series to run on.

Both strategies are attached in the file below. Also note that the name of the updated strategy is **Strategy77cClean.**

The download for Strategy 77c and 83c is only available via email. It is not available on the website.

As always, please let me know if you have any questions: Contact: Celan at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

<!-- paywall-break: everything below was behind the subscriber paywall -->

---

#### Download Strategy 77c and 83c using the link in the email.

For NT8, download strategies to your desktop or downloads folder; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop or downloads folder.

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://substack.com/redirect/90da55a7-e944-4985-9ae3-0612bb49bf0c?j=eyJ1IjoiY3hrZGQifQ.qtBSFF1RYv93vcvA5h3MvXSiRR7XeFAfGvKTVyf71iY).
