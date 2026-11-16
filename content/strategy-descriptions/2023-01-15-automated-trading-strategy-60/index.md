---
title: 'Automated Trading Strategy #60'
subtitle: In 1 year, Strategy 60 made a hypothetical net profit of $408K based on a basket of equity-based futures (ES, NQ, RTY, EMD, YM). Portfolio profit factor is 1.44, and 53% of trades are profitable.
date: '2023-01-15'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-60
slug: automated-trading-strategy-60
post_id: 96709159
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '60'
wordcount: 2182
comments: 0
reactions: 2
description: In 1 year, Strategy 60 made a hypothetical net profit of $408K based on a basket of equity-based futures (ES, NQ, RTY, EMD, YM). Portfolio profit factor is 1.44.
cover_image: images/6fcabb37-6364-4b91-987e-5a42ebce6da8_1685x582.png
downloads:
- file: downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf
  source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link
- file: downloads/gdrive/reversersi__1ocle5zBf8hJ7TluIJTajr2p3ESBLsp88/ReverseRSI.zip
  source: https://drive.google.com/file/d/1ocle5zBf8hJ7TluIJTajr2p3ESBLsp88/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/Copy of Strategy 60.zip
  source: https://drive.google.com/file/d/1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/view?usp=share_link
---

# Automated Trading Strategy #60

*In 1 year, Strategy 60 made a hypothetical net profit of $408K based on a basket of equity-based futures (ES, NQ, RTY, EMD, YM). Portfolio profit factor is 1.44, and 53% of trades are profitable.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-60) · 2023-01-15 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

We haven’t found the holy grail yet, but we get closer with every strategy. See below for the most recent performance chart, which provides:

- the strategy,
- the instrument to use for the strategy and the data series (all of our strategies are backtested on a minute-based data series from 1 - 60)
- the parameters,
- the trade count, and
- the max drawdown.

The max drawdown is the cumulative drawdown, not absolute. In other words, it is the most the account balance has ever fallen from its high (not $0), which is why we use ***it*** to calculate return rather than *absolute* drawdown.

You’ll also find the percentage of profitable trades, net profit (broken down by gross profit and loss), along with a few stats like # of trades per day, profit per day, profit per trade and profit factor.

The performance chart below is based on backtest results from December 1, 2021 to December 1, 2022.

![](images/936272ec-2229-4235-a4b5-f14080b2cb72_1878x685.png)

![](images/2a3ca2c7-593a-4bbf-943d-d37ec8432f6d_1883x663.png)

![](images/fae6023d-64b1-4011-b618-e87a766e51a3_1882x666.png)

![](images/fd0ae1d2-6178-4e61-87f3-dc85d864d4c7_1882x262.png)

*Click [here](../../../downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.pdf "source: https://drive.google.com/file/d/1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/view?usp=share_link") for the pdf. New strategies are added on a quarterly basis.*

For links to all strategies click [here](../2021-08-06-strategy-descriptions/index.md).

---

#### Strategy 60

Over the last two months, I’ve conducted a deep dive into the cash flow profile of our best strategies. I was particularly interested in strategies with a steady trend up for cumulative net income. What did these strategies have in common? Did they belong to a particular category or group?

I found that our best strategies fall into four main categories:

- Divergence strategies
- Breakout trading strategies
- Event-based trading strategies
- Trend trading strategies

Strategy 60 is a mixture of breakout and trend trading strategies. These strategies have a high win/loss rate (1.5 or above), which generally comes at the expense of profitable trades (<25%). While we’re still researching a few scalping strategies, our focus going forward is to look for trend, break-out and divergence strategies with a high win/loss ratio and high percentage of profitable trades.

These are the annual results of Strategy 60 when backtested on **1** contract for **5** different equity futures instruments. The backtest is from 1/1/2022 to 1/1/2023:

![](images/33323267-d2fb-491d-99db-7e4a62c2d7b0_1303x205.png)

*To recreate these results run Strategy 60 using a minute based data series defined by the period in the parameters column. 14 minutes, 13 minutes, 60 minutes, etc.*

The model shows a profit factor of 1.44, a net profit of $408K, a win/loss rate of 1.24 and a percentage of profitable trades of 53%, which is high given the win/loss rate. NQ actually has a win/loss rate of 2.56, which is phenomenal, but it’s at the sacrifice of profitable trades and drawdown.

I want to take a quick moment to address a question that I’ve received several times over the last three months — can you scale your results? The answer is yes. In fact, this is one of my favorite attributes of trading futures contracts. Once you identify a good strategy you can scale up rather quickly. It is not unusual to see trades for 20 to 30 contracts at a time (check your time and sales window).

The hard part for most is making the comparison between stocks and futures when it comes to account value. One way that appears to resonate is to **make a connection between max drawdown and share price**. The max drawdown is the lowest your account value has every dropped below its high (on an end of day basis, not fluid). This is why we use max drawdown as a measure of cost in return metrics. In the same way that you would use the share price of 1 share of stock as the cost of your initial investment, we use max drawdown as a measure of cost in return metrics.

So we can use average max drawdown as a measure for the cost associated with investing in one contract for one instrument.

As a quick example, if we have a $1 million account and we want to know how many contracts of each instrument to trade, we can use the following formula:

> Account value / average drawdown (rounded up) = # of contracts

If we use this formula we get: $1 million / $16,660. I like to give myself lots of wiggle room so let’s round up to a $20K for the average max drawdown. The answer is: $1 million/$20K equals 50, or 50 contracts. Think of this as your limit. Again, I like to build in several layers of wiggle room (my mentor used to refer to this as “cushions of protection”), so I’m going to use 25 contracts instead of 50. We’re using five instruments (EMD, ES, NQ, RTY, YM), so we’re going to run the model on 5 contracts per instrument (total 25 contracts) instead of 1 contract per instrument as it shows in the performance results above. These are the performance results:

![](images/f64f27ad-4a34-4546-97e9-636042fa60b6_1284x184.png)

*1 Year Backtest Model*

Instead of a total net profit of $408K, we have a net profit of $2M. This is because we’re using 20 contracts rather than 5. That’s the power of scale.

As a word of caution, and this is not evident in the model, the more contracts you use, the more you have to be mindful of slippage, but it also tends to increase profit factor in real-time results.

I’d also like to take a moment to discuss strategy performance results. In particular, why we’re focusing on a portfolio of instruments to level up rather than 1 instrument under several different data series. The reason we’re looking at using 1 instrument per portfolio is because using more than one instrument can impact strategy performance. In other words, being long 1 NQ contract traded on a 1 minute data series may get closed prematurely if a short on a 10 minute data series is opened. This doesn’t play out in backtests, but is a real concern in forward tests. As a result, we like to look for the best performance for a **portfolio of instruments**. In this way, there is no possibility that one strategy will interfere with the performance of another. In other words, you can level up on one instrument using the same data series, but not on one instrument using multiple data series.

Here’s an example of what the strategy looks like in chart form:

![](images/f967fd6e-585b-462d-b657-b23b9662bfbe_1685x582.png)

What it shows is that you benefit from volatility without taking on all the risk, which is exactly the kind of strategy we’re focused on this year. Something we’re working on in the future is a study on correlations between time of trade entry and profitable trades. NT8 provides analytics on time of exit, but not entry. It’s the entry that we need to isolate for strategies like Strategy 60.

Let’s get into the strategy description.

---

### Strategy 60 Description, Command Structure & Download (C#)

Strategy 60 combines my favorite indicator with one of my new favorite indicators that was introduced by a subscriber (thanks for the Christmas present Nick).

The indicator must be downloaded to Nt8 before use (it is not a part of the native indicator set) and I’ll provide the download link for you in a moment. What’s nice about both indicators is that they **use the same scale**, which makes it easier to use one as a **confirmation** for the other.

The two indicators are:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- Double Stochastics (DS)
- SmoothedRSIInverseFisherTransform (download indicator [here](../../../downloads/gdrive/reversersi__1ocle5zBf8hJ7TluIJTajr2p3ESBLsp88/ReverseRSI.zip "source: https://drive.google.com/file/d/1ocle5zBf8hJ7TluIJTajr2p3ESBLsp88/view?usp=share_link"))

#### Command Structure:

**Enter Long**

- SmoothedRSIInverseFisherTransform (30 minute) is greater than 90
- SmoothedRSIInverseFisherTransform (default data series) crosses above 90

**Enter Short**

- SmoothedRSIInverseFisherTransform (30 minute) is less than 10
- SmoothedRSIInverseFisherTransform (default data series) crosses below 10

**Exit Long**

- Double Stochastics (DS) crosses below 90

**Exit Short**

- Double Stochastics (DS) crosses above 10

*HyperParameters:*

- *RSIPeriod: 4*
- *EMAPeriod: 4*
- *DSPeriod: 10*

Data Series: See performance chart for data series optimizations. You can run this strategy on any instrument.

Here’s a gallery of screenshots from NT8 Strategy Builder:

![Strategy 60](images/35cd901c-243f-4684-bb15-1f27baf792ea_820x552.png)

![Strategy 60](images/fe447ccb-fb07-4d6a-ab9a-a17c270afde4_824x556.png)

![Strategy 60](images/e46759f5-e9ec-455f-9acc-9a79c71f2645_828x553.png)

![Strategy 60](images/d1a267ad-3c76-4d01-b6d1-a8b916e3416d_824x554.png)

![Strategy 60](images/23ab8fa3-15e6-4f6a-a4c6-002577a4f203_826x550.png)

*NT8 Strategy Builder*

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 60. Future research on Strategy 60 includes:

- Use of agricultural and FX futures to reduce max drawdown and MAE.
- Combine Strategy 60 with other trend based strategies to see if we can reduce false signals.
- Cross reference with events. Identify areas of highly profitable trades (Blue Zones) by time of day (trade entry), day of week, or event (Fed chair speech, rate action, CPI, PCE).
- Use daily optimizations. Walk-forward optimizations suggest this might be a good strategy for a 7/1 (optimization period/test) strategy.
- Reduce DoubleStochastic parameters from 10 to 5 for the lower threshold and increase the upper threshold from 90 to 95. There’s certainly enough trades to be able to do this without hurting results.

We will also be testing Strategy 60 in both real-time as well as via Apex evaluation accounts. The accounts will serve as an objective measure of performance and alternative to C2 that will be shared with subscribers in the Mudder Report. They will also serve as a sandbox for testing certain strategies that are difficult to run a backtest on like Strategy 0 (after it reaches the target it shuts off, and must be turned on again) and optimization intervals less than 1 year, i.e. daily optimizations. I’ll provide more information about this in the Mudder Report tomorrow.

The hunt continues…

Strategy 61 will be published on February 1. **The Mudder Report will be published tomorrow, January 16.** We’ve also got several strategies in the pipeline including:

- a strategy based on the velocity of price
- our first hedge strategy
- a scalping strategy based on divergence
- a scalping strategy based on 0 scale indicators
- a spread strategy based on the divergence between mini and micro contracts
- strategies optimized on MAE rather than profit factor

We are also in the process of testing certain instruments that appear to always perform better with our strategies than other instruments like EMD, KC, and FDAX. I believe the difference is due to lack of access, which means there might be an opportunity to exploit.

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 60 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/Copy%20of%20Strategy%2060.zip "source: https://drive.google.com/file/d/1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/view?usp=share_link") (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm). You can also download the platform and use for free (unless trading live) by going to their website: https://ninjatrader.com/.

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
