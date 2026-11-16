---
title: 'The Mudder Report: Q3 Forward Test Update '
subtitle: 'Two more weeks left in the Q3 Forward Test '
date: '2024-08-26'
updated: '2024-08-26'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-q3-forward-test-cc2
slug: the-mudder-report-q3-forward-test-cc2
post_id: 148111404
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Live Test
- Forward test
wordcount: 1168
comments: 0
reactions: 2
description: Two weeks left in the Q3 Forward Test
cover_image: images/3e09aa55-ab1e-4d2d-aaab-82bc82cb99e1_1456x742.webp
---

# The Mudder Report: Q3 Forward Test Update 

*Two more weeks left in the Q3 Forward Test*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-q3-forward-test-cc2) · 2024-08-26 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future (good or bad)—that’s what makes the hunt for the holy grail so difficult. **This is why the best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

**[FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

---

This has been one of the most volatile quarters we’ve had since the hunt started. In total, the portfolio made 5,172 trades and is down ~$479K. That’s not good.

The portfolio started off on a high note and then tanked with the sell-off. Even though we’ve retraced the sell-off, the portfolio is having a hard time making up for those initial losses.

Here’s a look at both daily (blue) and cumulative (red) profit on a daily basis:

![](images/a7a3248c-0233-422a-a2cd-eb052a586686_2048x1265.png)

The portfolio is currently at a cumulative net profit of -$479K.

I’ve already established that the portfolio is skewed positive, so it does better when the market does well. That’s what happened in the beginning of the quarter. Then the market started selling-off and the forward test portfolio followed suit. That sell-off was followed by a retrace, so why is the portfolio still down? In other words, why hasn’t the portfolio retraced as well?

About five of the most volatile strategies blew up because the account value fell below -$50K. In general, **the portfolio is less volatile** ***now*** because of it. As a result, **the climb out of negative territory is taking longer**.

Here’s a look at how each individual strategy has performed so far:

![](images/9367751c-77b1-4b03-81bd-a73cbd3527f0_897x2048.png)

AI Strategy 21, Strategy 40rev and AI Strategy 14 are in the lead based solely on net income.

Here’s a closer look at the top 10 strategies by net profit since the beginning of Q3 (6/30/24):

![](images/e2b6b84d-9dcb-4a4a-ae6c-c31c1be37c54_783x356.png)

This is a daily breakdown of **all variations** for the **top three strategies** above — the variations highlighted in yellow are the top three strategies above, all other strategies are only variations of the same strategy:

![](images/e439e488-d32c-4cd2-8517-2f70a2f80786_2400x1466.png)

AI Strategy 14 performs well for charts on a higher frequency (44, 46 min). This suggests a certain level of robustness that I welcome. In Q4, I’ll add higher frequencies to see if those perform better.

AI Strategy 21 performed well on the 81 minute chart, but not on the 75 min chart. The 75 minute chart appears to be more volatile than the 81 minute chart, and the 750 tick chart is even worse.

So what?

While I’m not surprised by the 750 tick chart, I am concerned that the 75 minute chart and the 81 minute chart are **close in frequency**, **but far away in performance**. This is a red flag. The 75 minute chart actually blew up mid-way through, which is why you don’t see any additional trades taken after a certain date. This is the reason I wanted to show **all variations** of the top three strategies—it gives a better understanding for why testing multiple variations of the same strategy is important. While we can never know how a strategy is going to perform in the future, a strategy with multiple variations that perform well makes a stronger case than one that does not.

**Based on the data above, even though AI Strategy 21 outperformed AI Strategy 14, I would select AI Strategy 14 for the Live Test over AI Strategy 21 because it appears to be more robust.**

Unfortunately, I only have one variation of Strategy 40_reverse running. This is a highly volatile strategy, but it’s still one of the best performing. In Q4, I’ll add additional frequencies and instruments to build a better profile for how the strategy performs.

### Instrument Analysis

I think the word for the quarter is “volatility”, but this is a known issue from the Live Test. The goal was to add additional instruments that are less volatile to the Q3 portfolio in hopes of decreasing the overall volatility of the portfolio. So instead of just doing a deep dive on specific strategies, I also want to look at the instruments. Here’s an overview of how all instruments are performing:

![](images/ba2aa181-2a49-40e9-a3ed-e7839851002c_1758x835.png)

This table contains a lot of information. Most importantly, it shows how each instrument in the portfolio performed, regardless of strategy, based on net income, profit factor, MAE and income-to-MAE. It also suggests that the top performing instruments by profit factor and income-to-MAE are: 6E, GC (8/24 contract), QO, and ZS — YM gets an honorable mention. This is a sign of strength. I’ll be adding additional contracts to these instruments/strategy variations for Q4.

#### Final Thoughts & Next Steps

There are two more weeks left in the quarter and what an amazing quarter it’s been.

Where do we go from here?

We’ve got to continue to refine the portfolio with a focus on what works and what doesn’t. I knew that most of the strategies in the Q3 portfolio performed well already, but did not know which variation was performing well. This quarter I have more insight into variation, which includes both the bar frequency and instrument.

I’ve already started to develop the Q4 portfolio which will:

- add additional instruments to strategy variations that performed well.
- add additional bar frequencies to those strategies that performed well. In addition to minute, I’d also like to try out range, Renko and tick.
- add more variations of Strategy 40_reverse.
- add more variations of AI Strategy 14.
- add time filters to strategies with over 100 trades for the quarter (like Strategy 84).
- add a short leg to strategies that perform well, but don’t have a short leg, like AI Strategy 6. I’ve already been testing a few of these strategies and results are promising.

I’m also still working on merging/integrating the primary attributes of Strategies 40_rev and 44 to see if we can create a *more perfect union.* In particular, I’m using LLMs to help create dynamic threshold levels.

Some of you are more vocal than others, but I’d like to hear from everyone, especially those of you I’ve never heard from. **I feel like we’re at a critical juncture** and could really use your feedback. Where would you like to see this go? Is there an angle in the hunt I’m missing or overlooking?

Look for another update in two weeks.

Please let me know if you have any question/comments/suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com
