---
title: 'The Mudder Report 3.0: 6/11/23 - 7/7/23 (Week 21-22)'
subtitle: 'The portfolio is up $126K YTD. '
date: '2023-07-13'
updated: '2023-07-13'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-61123-7723-week
slug: the-mudder-report-30-61123-7723-week
post_id: 134169735
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
wordcount: 1409
comments: 0
reactions: 2
description: The portfolio is up $126K YTD.
cover_image: images/2ae69262-ac4f-40ad-a4fd-fb112ddf6b6a_1200x742.png
---

# The Mudder Report 3.0: 6/11/23 - 7/7/23 (Week 21-22)

*The portfolio is up $126K YTD.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-61123-7723-week) · 2023-07-13 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart.

The goal of the Mudder Report is to track our best backtested strategies **based on real-time trade data**. In other words, these are the results of the **forward test**. The trades are being made on a simulated account, so the results are still hypothetical, but the **data driving the simulation is live**.

This is where we were after 20 weeks:

![](images/47a52c51-55d4-4527-a5be-62cf6820e787_677x964.png)

The first column is the Strategy, the second column is net profit (YTD), and the third column is the approximate start date. Strategy 44 was leading the pack.

Here’s another way to look at performance after week 20:

![](images/d8784b60-4042-4d6a-ac3f-26808ea542ea_1200x742.png)

So where are we after week 22?

Before showing you the chart, I’ve been trying to come up with better ways of looking at the data provide by NT8s trader performance report. The following chart is slightly different, but it gives us more information. The only thing it’s missing is trade count, which I’ll try to add going forward.

![](images/b3edaa1e-2e4d-4103-9714-9c78a25a9202_2531x1006.png)

Let’s walk through the chart data:

- The second column is the approximate start date for each strategy. The earliest date is 1/2/23, the latest is 6/19/23.
- [Max MAE, ETD and MFE](../../ats-research/2021-09-22-can-we-use-mae-mfa-and-etd-to-improve-949/index.md) are useful for understanding how the strategy moves in fluid (raw) form as well as the volatility (risk) associated with the strategy.
- MFE/MAE gives us the ratio of a favorable move to an unfavorable move. The higher the ratio, the more favorable the average movement is for the strategy. It’s also a way to measure the effectiveness/efficiency of the entry command.
- MFE/ETD tells us how much you’re leaving on the table. The smaller the ETD the better, so you want a high MFE/ETD ratio. It also tells us that the strategy’s performance could improve with a better exit strategy.
- Strategy 57 has the highest MFE/MAE. It also has a high ETD, which means there’s a good opportunity to improve the exit strategy. Strategy 41a has the second highest MFE/MAE, and the MFE/ETD is relatively high as well. Strategy 68 has the highest MFE/ETD followed by Strategy 43, so we might be able to learn something from their exit commands. Perhaps we can Frankenstein our way to the holy grail by cutting and pasting the entry command for the strategy with the best MFE/MAE stats with the exit command from the strategy with the best MFE/ETD stats.
- The 10th column is net profit followed by profit factor. Strategy 44 has the highest net profit at $50K, followed by Strategy 2—but take a look at Strategy 2’s Max MAE—it’s the highest on the chart at $8,295, which explains why the strategy’s performance is so volatile. Strategy 57 has the highest profit factor, which confirms the power of a high MFE/MAE ratio. It also suggests that Strategy 57 has the potential to command an even higher net profit if we can improve the exit strategy. I think Strategy 26 also has a lot of potential for improvement—it has the third highest profit factor with a relatively low MFE/MAE and MFE/ETD ratio.

Note: Strategies 6, 7, 13, 15, 29, 31, 32, 54, 56c, 60, Portfolio 2, and Portfolio AQ123 have been removed for poor performance. EMD & YM have also been removed for poor performance across all strategies. In hindsight, I wish I’d kept these strategies in the forward test just to have the data, but my original goal was to curate a portfolio of the highest performing strategies in hopes of finding one or two that could be traded live.

I think it’s important to remember that only ~35% of our 60+ strategies have been forward tested so far. Among those that have been forward tested, I see room for improvement even in the strategies that are performing well. Over the next year my priority will be transitioning from a focus on strategy development to forward testing. Best case scenario, I’d like to post the results of each strategy in real-time. If you have any ideas on the best way to do this, please let me know.

So, what strategy would I trade today? That’s hard to say. I like Strategies 44, 57 and 26. It looks like they also have opportunity for improvement so I’ll be looking at what that might look like.

Something else I want to point out is what looks like alpha decay in some ways and possibly increased volatility in other ways. I’m still trying to figure out if the issue is due to alpha decay or poor backtest accuracy, but I can give you a clearer picture of how it’s impacting each strategy and in what months.

Here’s a chart tracking monthly net income.

![](images/38c7d047-ed8a-43cd-90d1-a4dcd1144d5b_1862x993.png)

As you can see, the beg. of the year has a strong start and has been hit or miss over the last four months. July is already the worst in net income.

Here’s a visual to help as well:

![](images/2ae69262-ac4f-40ad-a4fd-fb112ddf6b6a_1200x742.png)

The alpha decay isn’t impacting all strategies. Strategy 43 took a dive in May, but made a nice recovery in June and July. You’ll also notice that while net income grows lower and lower from January to July, you don’t have the same drop on the topline where there’s more of a V shape until you hit July. I will continue to monitor.

### Housekeeping

I made mention of this last week, but I want to repeat it again: I’ll be winding down this portion of the hunt in the fall of 2024 (~100 strategies). I know that’s a ways off from now, but I’m big on managing expectations and wanted to let you know. I’d like to place greater focus on live forward testing and research rather than new strategy formulation.

In other news, at least once a week I receive an email from a hedge fund manager or trading group asking me to join their effort. I rather like the life I’ve curated so that doesn’t interest me at the moment, but I **have** become very interested in some of your ideas.

At the moment, ATS is composed of many different types:

- Some take the strategies and sell them.
- Some take the strategies and forward test them on a simulated account.
- Some take the strategies and trade them on a live account.
- Some develop new strategies and never share them with me.
- Some develop new strategies and share them with me.
- Some develop new strategies and share them with me and the group.

It’s the last two groups I’d like to make the following pitch to:

As some of you know, I’m putting together a working group. The purpose of the group is to provide a safe space for ATS traders to share strategy ideas. I’m looking for a mathematician (or someone with a really good understanding of probabilities) and a project manager with 15 to 20 hours per week to dedicate to what may evolve into a business venture. If you’re interested in joining the group, please let me know how you can contribute.

**In other news, all subscribers as of August 1 will receive 1 month free as I will be traveling.**

Upcoming posts between now and then:

- Q2 update: 7/14 - 7/15
- Strategy 70: 7/15 - 7/16
- I’d also like to publish our first manual strategy (if time allows) before my vacation.
- HWR strategy update - ?
- ATS Working Group: We’ve got two very interesting posts coming up, so be on the look out. One is based on one of my favorite indicators and the other is a continuation of the AI hunt.

Please let me know if you have any questions and/or would like to make a request for a specific post prior to August 1.
