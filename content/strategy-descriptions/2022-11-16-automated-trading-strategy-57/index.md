---
title: 'Automated Trading Strategy #57'
subtitle: The Strategy 57 portfolio has a profit factor of 2.93 on 233 trades. It is profitable 64% of the time and has a Sortino ratio of 2.29.
date: '2022-11-16'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-57
slug: automated-trading-strategy-57
post_id: 81771102
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '57'
wordcount: 1508
comments: 0
reactions: 2
description: The Strategy 57 portfolio has a profit factor of 2.93 on 233 trades. It is profitable 64% of the time and has a Sortino ratio of 2.29.
cover_image: images/743f6f1c-83ba-4dc7-af96-17ef700f82f3_1307x443.png
downloads:
- file: downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/Copy of Strategy 57.zip
  source: https://drive.google.com/file/d/1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/view?usp=share_link
---

# Automated Trading Strategy #57

*The Strategy 57 portfolio has a profit factor of 2.93 on 233 trades. It is profitable 64% of the time and has a Sortino ratio of 2.29.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-57) · 2022-11-16 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. Trading futures is **extremely risky**. If you trade futures live, be prepared to **lose your entire account**. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

Click on the table to enlarge.

![](images/48ec08f6-83fb-4ea3-8dee-d92a513bcd18_1625x692.png)

*Strategy 57 data based on backtest from 11/01/21 to 11/02/22.*

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

We haven’t found the holy grail yet, but we get closer with every strategy. For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

---

---

A few months ago a subscriber asked me how we go about creating strategies. It’s a process, but I think our edge is that we focus on what works as traders.

For this strategy, we’re looking for the perfect trade opportunity. One that is rare and screams out at you because it gives results like this:

![](images/8a4fa686-2313-431d-bf03-c8bcf5bcc7ca_1313x214.png)

*Strategy 57 Performance Chart*

*The first column is the instrument, the second column is the profit factor, the fourth column is the total net profit, and the eighth column is the max drawdown for each contract.*

As you can see:

- This strategy uses 6 futures contracts (CL, ES, GC, NQ, RTY, & YM) to net a profit of $82K for the year.
- The combined portfolio has a profit factor of 2.93 profit factor and 233 trades. In other words, it made almost 3x more than it lost.
- Strategy 57 is profitable 64% of the time and has a Sortino ratio of 2.29.

I also used a Portfolio Analyzer to understand the true nature of the drawdown. Ninjatrader’s Strategy Analyzer can tell us what the largest drawdown was for each strategy, but not each strategy when run concurrently as a portfolio.

As you can see from the chart below, the cumulative drawdown for this portfolio is actually $8,380, not $3,633. **That‘s with all 6 contracts running at the same time. So the most the account balance falls from its high is $8,380. This suggests you want to have at least $10K in the account at all times.** Additionally, the lowest the portfolio went below $0 profit is $1,687. So if this strategy was started on an account with a balance of $50K, the lowest the account balance would have gone is $48,313. Put yet another way, based on a one year backtest, this portfolio strategy made a net profit of $82K, and never lost more than $1,687 (absolute drawdown) for the entire year (11/1/2021 - 11/1/2022).

![](images/c2db0664-e342-4bb3-99d6-f72b6432c892_1144x466.png)

Now, let’s talk about what special situation Strategy 57 is capturing.

### Strategy 57 Description, Command Structure & Download (C#)

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategy 57 is a strategy that focuses on a special situation when the price gaps higher or lower than the previous bar. In particular, it’s when the low on the current bar is greater than the high from the previous bar OR when the high on the current bar is less than the low of the previous bar.

- Gaps are spaces on a chart when the price significantly jumps from one price to another.
- Gaps occur as the perceived value of the instrument changes quickly due to underlying factors (fundamental or technical).
- Specifically, we’re looking for breakaway or continuation gaps, but gaps can also be a sign of exhaustion, which is why you need to build in more than one natural exit.

This is an example of what the short trade looks like:

![](images/50e26e5a-fe2a-4a17-ac0a-42e71d8bf4e6_1311x566.png)

When you see a gap like this in trading it is generally a sign of more to come in the direction of the gap. If the gap is up, the trend is going up. If the gap is down, the trend is going down.

### Command Structure:

The basic structure for Strategy 57 is as follows:

**Enter Long when:**

- Low from the current bar is greater than the high of the previous bar.

**Exit Long when:**

- Ask = close from the previous bar.

**Enter Short when:**

- High from the current bar is less than the low from the previous bar.

**Exit Short when:**

- Bid = close from the previous bar.

**Exit Long when:**

- MACD (MACD plot) crosses above MACD (Avg plot)

**Exit Short when:**

- MACD (MACD plot) crosses below MACD (Avg plot)

***Additional details:***

- **Data Series: depends on the contract, see ‘parameters’ column in the performance chart above. The first number in the parameters column is the data series in minutes. For example, if the first number is 12, then the data series is 12 minutes.**
- Stop loss: Unlimited (10,000 ticks)
- Take profit: Unlimited (10,000 ticks)

### Creating the strategy in NT8 Strategy Builder

These are the default settings for the strategy in the NT8 Strategy Builder:

![](images/c856039a-4b23-4b70-ba80-a4e0ba6330a1_823x713.png)

This is the Inputs and Conditions tab from the strategy. It shows all the variables we’ve added to create a stop loss and take profit. Both are set to 10,000 ticks or unlimited. You can tighten them if you want, but it will change the performance of the strategy.

![](images/b3d3fce6-d6c3-465b-ad9a-5b5588a6688e_823x712.png)

This is the first tab in the strategy from the NT8 Strategy Builder.

![](images/80d7871c-ee80-4d68-876b-d5596e0228a2_823x712.png)

This is the second tab in the strategy from the NT8 Strategy Builder.

![](images/653fe648-2522-4c17-a233-552a6f2993f4_822x716.png)

This is the third tab in the strategy from the NT8 Strategy Builder.

![](images/8b491764-bda2-4528-a693-6d02cf145ea3_827x718.png)

This is the fourth tab in the strategy from the NT8 Strategy Builder.

![](images/5d3a40a4-f0a4-4ecd-b206-dd2d1f847f6c_824x713.png)

This is the fifth tab in the strategy from the NT8 Strategy Builder.

![](images/17f00a31-78eb-429d-9141-b586c261dba6_825x712.png)

This is the sixth tab in the strategy from the NT8 Strategy Builder.

![](images/00b37def-cdf8-4f6e-a29e-d0fea28717fd_829x712.png)

Finally, here’s the last tab for stops and take profit orders:

![](images/b97fe333-04d3-4030-bec4-9c051681118d_827x717.png)

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 57 and we’re looking forward to testing it out in real-time. The best thing about the strategy is the high profit factor, win/loss rate and percentage of profitable trades (the trifecta). The worst thing about the strategy is the low trade count. We’re currently looking at other variations around exit options to either increase profitability or trade count.

The hunt continues…

Strategy 58 will be published on December 1. If you have any questions about duplicating results, please let me know or comment below.

---

---

## **Download Strategy 57 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/Copy%20of%20Strategy%2057.zip "source: https://drive.google.com/file/d/1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/view?usp=share_link") (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

*Performance Chart Column Definitions:

- **Strategy** - The name of the strategy.
- **Trades** - The number of trades used in the backtest to analyze performance. Our goal is ~1,000 trades for comparison.
- **Start date**- The beginning date of the backtest.
- **End date** - The ending date of the backtest.
- **# of days** - The number of days in the strategy.
- **Drawdown** - This refers to the maximum drawdown statistic, which provides you with information regarding the biggest decrease (drawdown) in account size experienced by the strategy. Drawdown is often used as an indicator of risk.

  *Drawdown = single largest Drawdown*

  As an example, your account rises from $25,000 to $50,000. It then subsequently drops to $40,000 but rises again to $60,000. The drawdown in this case would be $10,000 or -20%. Take note that drawdown does not necessarily have to correspond with a loss in your original account principal.
- **Return on Max Drawdown** - We’ve added a dollar value for max drawdown along with a measure of return (return on max drawdown), which is calculated by dividing net profit by the max drawdown. In this way, max drawdown is considered the max capital investment. You can use the dollar value of max drawdown as a proxy for how much capital you need to trade the strategy. And, the higher the return on max drawdown, the better the strategy is in terms of risk/reward.
- **Percent Profitable** - This is a metric that shows the number of winning trades divided by the number total trades.
- **Profit** - The net profit made on the strategy for the backtest.
- **#trades per day** - The average number of trades made per day using the strategy.
- **Profit / Day** - The average profit made per day.
- **Profit / Trade** - The average profit made per trade.
- **Lowest daily new profit** - The worst performing day of the strategy in the backtest.
- **Highest daily net profit** - The best performing day of the strategy in the backtest.
- **Profit Factor** - Gross Profit divided by Gross Loss
- **Lowest daily cumulative new profit** - The worst performing day on a cumulative basis.
- **Highest daily cumulative net profit** - The best performing day on a cumulative basis.
