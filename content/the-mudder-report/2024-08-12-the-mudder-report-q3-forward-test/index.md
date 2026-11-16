---
title: 'The Mudder Report: Q3 Forward Test Update '
subtitle: What a week!
date: '2024-08-12'
updated: '2024-08-12'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-q3-forward-test
slug: the-mudder-report-q3-forward-test
post_id: 147553823
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Live Test
- Forward test
wordcount: 1898
comments: 0
reactions: 2
description: What a week!
cover_image: images/photo-1584895738303-1bc3562a77b9-72090fa8fb.jpg
---

# The Mudder Report: Q3 Forward Test Update 

*What a week!*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-q3-forward-test) · 2024-08-12 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future (good or bad)—that’s what makes the hunt for the holy grail so difficult. **This is why the best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

**[FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

---

***Housekeeping:***

My apologies for getting this out later than expected. I’ve been traveling and there’s bad weather in the area.

Also, a few of you have asked me if I’m trading any strategies live. I understand the confusion. Hopefully, I’ll have an opportunity to create a timeline in the fall. As a quick review, I used to only publish backtests. Backtests are third fiddle to forward tests, and forward tests are second fiddle to live tests.

**Backtests** are run on historical data using a simulation. This allows for errors in the historical data file as well as in the way the data file is used (OHLC) to simulate bars. Bars that require more than these four data points are often wrong. Bars that take longer to form (60 minute) are more reliable than bars that form quickly (1 minute). In other words, you can’t rely on backtests: garbage in-garbage out.

**Forward tests** use live data on a simulated account. So the data is real, not historical. The chart is also live, so the simulation can use more than four data points to create each bar. As a result, I can confidently say that the performance data received from forward tests is better for decision making. That doesn’t mean that the strategy is going to behave the same in the future. It merely gives us a better understanding for how an animal moves.

Knowing what I know now, I would **never** run a strategy live that I hadn’t forward tested for at least a few months first.

**Live Tests** are the best, but they are also the riskiest. Unlike the ATS Forward Test, the ATS Live Test was conducted on a **live** account, not a simulated account. ATS ran our first live test in January of 2024. It ended in June up 196%. It was terrifying at first, but then the process of “letting go” got easier. The experience provided many insights that you can read about in Live Test updates. Needless to say, my goal for the next four months is to find the best strategy or strategies to run in the next Live Test.

I hope this helps those of you that may be new to automated trading and/or ATS. Please let me know if you have any additional questions and click [here](../../newsletter/2022-05-26-frequently-asked-questions/index.md) for a list of FAQs.

Let’s get into it…

---

![white paper with i love you print](images/photo-1584895738303-1bc3562a77b9-72090fa8fb.jpg)

*Photo by Markus Spiske on [Unsplash](https://unsplash.com)*

What a week guys! After last Monday’s panic selling, the market nearly wiped out its losses for the week. The performance played out in the ATS Forward Test portfolio as well— **net profit came in flat to positive at $1,428 on 671 trades.**

It all started two weeks ago, actually. After the Fed announced *no change*, traders that had baked in easing threw a tantrum and markets panicked. If nothing else, we learned that **the market is extremely sensitive (and far-reaching) these days**. From investors and business owners crying over no-rate cuts to an unwinding of the [yen](https://www.channelnewsasia.com/business/yen-tumbles-boj-downplays-chance-hikes-calming-markets-4531571) carry trade, the markets are finding it increasingly hard to settle on price. In other words, there is a great deal of uncertainty in the air. Looking at it from a trading perspective, this is part of a pattern: a cooling-off period before the next run-up. Don’t forget, [GDP](https://www.bea.gov/news/2024/gross-domestic-product-second-quarter-2024-advance-estimate) is still at 2.8%.

There are those that say volatility is the price of return, put another way, risk is the price of profit, but I’m convinced that does not have to be the case. After running a live test from January to June of this year using ATS strategies, experiencing all the ups and downs, and the emotions that come along with those ups and down, I’ve changed my fitness test a bit. Instead of a focus on one factor, ie, net profit or profit factor, my fitness test for strategy viability is a combination of three things: max adverse excursion (MAE), profit factor and trade count. Net profit, is still the primary filter, but these are the metrics *I* use to prioritize. Prioritization is critical when trading multiple strategies, especially if they are highly correlated.

[Two weeks](../2024-07-29-the-mudder-report-28-mudder-strategies/index.md) ago we looked at:

- which strategy variations performed well
- which instruments performed well
- how well AI-generated strategies performed ag. non-AI generated strategies

This week, I’m going to provide you with three different lists:

- a list prioritized by net profit
- a list prioritized by profit factor
- a list prioritized by MAE

Depending on your goals and account type/size, each of these lists can help to align and prioritize your portfolio with your goals.

We know that almost all strategies in the portfolio perform well when the market goes up. Some do better than others. Likewise, some do better than others when the market goes down. With such a volatile and crazy market, the question is: which strategies were able to do both?

**[Strategy Links](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

Well, out of the 140+ strategy variations in the Q3 Forward Test, these are the high performers. It’s important to note that the strategies in the Q3 Forward Test were chosen based on their overall performance in the Q1 and Q2 portfolio, which is to say, their performance has already been confirmed by forward tests on some level. We’re getting close…

### Top Strategies By Net Profit

Here’s a chart of the top 20 strategies in the Q3 Forward Test so far by net profit…

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/2bad6aaa-b7ef-4e7b-b6e4-fdfb2e75ed2f_1634x702.png)

Strategy 40_rev is still in the #1 spot with 13 trades, a profit factor of 3.72 and a net profit of $41,340. This is ~$4K and two trades *more than* it was in the review I published last week. That review discusses how [Strategy 40_rev](../../newsletter/2024-08-08-is-this-the-one/index.md) came to be, what it is and how well it’s been performing over the last five weeks. With a profit factor higher than 3.00, this is one of four strategies that made it onto two lists (highest net profit and highest profit factor).

I’m going to skip over AI Strategy 21 and talk about AI Strategy 6. AI Strategy 6 is one of three AI generated strategies that made it through the storm in the last Mudder Report. At that point, the strategy was up $1,865. This week the strategy is up $40K. This is exactly how I want a strategy to work. I’ll be keeping an eye on AI Strategy 6 for entry into the next live test in January 2025. To read more about the first live test, click [here](../2024-07-15-mudder-report-live-test-strategies/index.md).

Finally, I want to discuss Strategy 32. Strategy 32 is one of my favorite strategies. It was one of my favorite strategies in Q1 and Q2 as well, which is why I included many variations of it in the Q3 Forward Test. I was surprised when only one variation showed up on the leader-board two weeks ago. That variation was up $15,060 on 4 trades at the time. In particular we’re talking about the variation that trades on the 86 minute chart, with 444324 parameters. Last week, the same variation of Strategy 32 came in 5th place overall with a net profit of $17,875.

### Top Strategies By Profit Factor

As promised, I also wanted to look at Profit Factor this week. These are the top strategies by Profit Factor (profit factor greater than 3):

![](images/6deb09fe-1dcd-4c39-947a-b275eea70eaa_1636x1178.png)

So we’ve got ~18 strategies with a perfect profit factor. The higher the trade count, the more meaningful.

It’s also important to monitor MAE for these strategies. Just because a strategy has a perfect MAE, doesn’t mean the account did not experience a significant intra-trade drawdown. For example, Strategy 44b is a high win rate strategy. It’s made 12 trades since the beginning of July, and they’ve all been profitable. This strategy also has a max MAE of $1,435, which means that out of all 12 trades, the highest MAE was $1,435, which bodes well for the strategy, but the strategy only makes $100 per trade, so you need to decide if those risk metrics align with your goals.

### Top Strategies By MAE

Finally, let’s look at my favorite group. Here’s a list of all strategies with an MAE less than $1K:

![](images/75b40e00-0158-425f-adc0-157c24fceb31_1634x734.png)

For a deeper dive on the use of MAE, MFE and ETD as trade stats, click [here](../../ats-research/2021-09-22-can-we-use-mae-mfa-and-etd-to-improve-949/index.md).

Not surprisingly, we have a lot of micro contracts and non-NQ instruments on this list, which is one reason I wanted to add more of both to the Q3 Forward Test. One of my favorite strategies here is 84, which has a high trade count for both M2K and MES, however, MES had the better performance with $1,275 on a profit factor of 3.30 and a max MAE of only $267. I also like 83a, b and c, but I need to see more trades.

Do any strategies appear in all three charts? In other words, are there any strategies with a high profit factor, high net profit, and low MAE? The answer is no. This is a hard combination to find, however, the following four strategies are found in two charts:

- SimAccount84_QO59min_TFTT, appears in
- SimAccount83b_ES87min
- SimAccount83c_ES86min_14141
- SimAccount40_NQ84min_42-43201 (Strategy 40_rev)

None of these strategies are a surprise. I just wrote a review about the glory of Strategy 40_rev.

[Strategy 83](../../ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md) (a, b and c) were created based on the best entry (MAE, MFE) and exit signals (ETD) from those strategies that had the best performing entry stats in the Q1 and Q2 forward test, so I’m not surprised they made the top of two lists.

[Strategy 84](../../newsletter/2024-06-29-automated-trading-strategy-84-dormancy/index.md), which is really just a time filter placed on an MACD cross, has also been performing very well. If you think about it, a time filter can also be used as a proxy for a market regime filter if volume is the primary determinant. I’m looking forward to applying this filter to our best strategies in Q4.

#### Final Thoughts & Next Steps

Where do we go from here?

- I’d like to add a short leg to some of the worst performing strategies that only go long.
- I’ll be looking at merging/integrating the primary attributes of Strategies 40_rev and 44 to see if we can create a *more perfect union.*
- I’m also working on something a little different, but I’m unsure of the timing and/or if it can be done so I’ll have more on that to share with you next week.

Look for another update in two weeks.

Please let me know if you have any question/comments/suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com
