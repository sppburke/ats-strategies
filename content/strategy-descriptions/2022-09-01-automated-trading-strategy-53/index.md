---
title: 'Automated Trading Strategy #53'
subtitle: Based on our backtest, the portfolio made $126K with a profit factor of 2.54.
date: '2022-09-01'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-53
slug: automated-trading-strategy-53
post_id: 69576493
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '53'
wordcount: 2127
comments: 2
reactions: 0
description: Based on our backtest, the portfolio made $126K with a profit factor of 2.54.
cover_image: images/49cec0bd-fc61-4ca5-8308-eb6441181009_2195x549.bmp
downloads:
- file: downloads/gdrive/copy-of-strategy53__18hPQQFPgHbmaecvL-nbgwEYmcpiVg_C5/Copy of Strategy53.zip
  source: https://drive.google.com/file/d/18hPQQFPgHbmaecvL-nbgwEYmcpiVg_C5/view?usp=share_link
---

# Automated Trading Strategy #53

*Based on our backtest, the portfolio made $126K with a profit factor of 2.54.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-53) · 2022-09-01 · Strategy Descriptions · paid subscribers

*There is no guarantee that any strategy will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. **Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent performance chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/e7831117-3964-458a-a266-dbeb0032258e_1810x673.png)

![](images/eb230c77-0c50-4eb9-bbde-12409404d1cd_1823x453.png)

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

Today, we’re introducing Strategy 53.

**As a I said at the end of [Strategy 52](../2022-08-02-automated-trading-strategy-52/index.md),** most strategies don’t perform the same in all markets. The few that do tend to rely on market extremes. Strategy 52 is a strategy that relies on extremes. Extremes provide opportunities regardless of the market, but they are generally found in trending or directional markets rather than sideways markets.

In addition to extremes, a trader could also make a lot of money by being able to identify when a market is trending or moving sideways. A sideways or consolidating market is one without a trend. It’s usually caught in a tight range or consolidating. How can we think about this in terms that an automated strategy can understand and identify?

Well, we know that trending markets generally happen with volume. We also know that price tends to move quickly in trending markets. So, one way to identify a trending market with the use of indicators might be to **isolate on high volume, high price change areas** — in other words, you’re looking for a profile that is marked by high volume on a fast moving price. Now just because you’ve identified a high value area, doesn’t mean you’re always going to find a profitable trade opportunity there, it just narrows your search. In the strategy description below, I’m going to show you how we identified areas of opportunity within these high value areas.

There are 9 contracts within this portfolio:

- CC - Cocoa; 100 minutes
- CL - Crude Oil; 83 minutes
- CT - Cotton; 68 minutes
- ES - E-Mini S&P 500; 91 minutes
- GE - Eurodollar; 59 minutes
- KC - Coffee; 92 minutes
- NQ - E-Mini NASDAQ 100; 75 minutes
- RTY - Russell 2000; 89 minutes
- ZN - 10 Year Note; 74 minutes

Based on our backtest, the portfolio made $126K with a profit factor of 2.54. Each instrument is optimized based on a minute based data series.

![](images/e3af2d26-e33a-499f-99fe-aa318cc7b622_2096x246.png)

*click on image to enlarge*

You can also trade any of these contracts alone. This is the cumulative net profit of the strategy based on 1 NQ contract:

![](images/49cec0bd-fc61-4ca5-8308-eb6441181009_2195x549.bmp)

As you can see, it is marked by sharp movements up and lengthy, yet shallow, draw-downs. It has:

- an annual net profit of roughly $30K,
- a max drawdown of only 1.52%,
- a ‘lowest’ daily low of -$750,
- a ‘highest’ daily high of $7,565.

It also never falls below -$30 (cumulative net profit). So this is a strategy that never went below -$30 on a cumulative basis and never lost more than -$750 on any given day.

You can also trade KC, which has a net profit of $23K, a profit factor of 5.09 and a percent profitability of 71%. This is the cumulative net profit performance chart based on the KC contract:

![](images/1a87cf32-5895-46c6-86a5-500dfe64d2e6_2200x543.bmp)

KC is smoother and has a steadier movement upward in contrast to NQ. KC is less volatile than NQ so net income is lower, but profit factor is higher. This is often the performance trade-off among instruments and we’re using this trade-off as a way to maximize the strategy’s performance (more on this later).

In total, there are 651 trades in this portfolio (based on the backtest) with a net profit of $126K and profit factor of 2.54. You’ll also notice that the number of profitable trades is 44%, which is low. This is because Strategy 53 has an average win/loss ratio of 2.94. That means the average winning trade is 2.94x more than the average losing trade. In dollar terms, the average losing trade is $246 while the average winning trade is $724. All together, this is telling us that Strategy 53 is ***very good at cutting losses and increasing gains.*** This is a strategy that trades on high volume on a fast moving price, so this makes sense. I’ll talk about the indicators we use and why that is in the strategy description.

Now, let’s get into how to recreate Strategy 53 from a description. I’ll start with the concepts and indicators used so you can recreate using whatever platform/language you’re familiar with. I’ll also show you the command structure within Ninjatrader 8’s strategy builder. The strategy is also available for download (C#) below. Remember, you can test all strategies by duplicating our backtest results above and if you need help, just send me an email.

*For links to all strategies available within the ATS subscription, click [here](../2021-08-06-strategy-descriptions/index.md).*

*For links to all strategies available within the ATS Mini subscription, click [here](https://atsmini.substack.com/p/ats-mini-strategy-links).*

---

### Strategy 53 Description & Download

Strategy 53 is a strategy that seeks to identify high volume trading opportunities on a fast moving price.

<!-- paywall-break: everything below was behind the subscriber paywall -->

One way to do this is by comparing the rate of change (ROC) of price and the ROC of volume. In particular, for the sake of comparison, we’re going to look at the MACD of the ROC of price and the MACD of the ROC of volume.

Here’s the command logic:

**Enter Long**

When the MACD of the ROC of Volume > the MACD Average of the ROC of Volume

When the MACD of ROC of Price crosses above the MACD Average of ROC of Price

*(the MACD of the ROC of Volume is calculated by using Volume as the data series for the ROC, and the ROC of Volume as the data series for MACD — I’ll show you what this looks like in the Ninjatrader 9 Conditions and Actions tab in a moment)*

**Exit Long**

When the MACD of ROC of Price crosses below the MACD Average of ROC of Price

**Enter Short**

When the MACD of the ROC of Volume < the MACD Average of the ROC of Volume

When the MACD of ROC of Price crosses below the MACD Average of ROC of Price

**Exit Short**

When the MACD of ROC of Price crosses above the MACD Average of ROC of Price

Parameters:

Stop Loss: 50

Take Profit: Unlimited

Time Series: Varies (see chart below)

- CC - Cocoa; **100 minutes**
- CL - Crude Oil; **83 minutes**
- CT - Cotton ; **68 minutes**
- ES - E-Mini S&P 500; **91 minutes**
- GE - Eurodollar; **59 minutes**
- KC - Coffee; **92 minutes**
- NQ - E-Mini NASDAQ 100; **75 minutes**
- RTY - Russell 2000; **89 minutes**
- ZN - 10Year Note; **74 minutes**

Within Ninjatrader 8’s Strategy Builder, the tabs look like this:

**Enter Long - Tab 1**

![](images/06296c91-58df-4f8c-8ca2-6312c8bb36b6_829x569.png)

**Exit Long - Tab 2**

![](images/b1be998a-2b5f-4e66-bb08-f434b262e9b0_819x565.png)

**Enter Short - Tab 3**

![](images/8d9713a1-3ae2-4205-84b2-e09589488998_826x572.png)

**Exit Short - Tab 4**

![](images/18a47e6e-de5f-448f-a9ca-fbd41dab48ad_820x569.png)

So, we’ve carved out an area of value to be when the MACD ROC of Volume is greater than the MACD Average ROC of Volume. Within this area of value, we’ve identified the point at which the MACD ROC of Price crosses above the MACD Average ROC of Price. Here’s an example from the NQ 75 minute chart:

![](images/18811549-2638-4f1a-8dd2-015f2e8827ff_915x740.bmp)

You will notice that sideways action generally occurs when the MACD (ROC of Volume) is less than the MACD Average (ROC of Volume) and that trends generally occur when the MACD (ROC of Volume) is greater than the MACD Average (ROC of Volume). This is due to an increase in the volatility of volume. When the volatility of price also breaks through, we have an opportunity.

---

#### **Strategy Development: What’s on deck?**

We’re looking at a way to improve profitability by using On Balance Volume (OBV) as a way to help further define the area of value. Instead of using the MACD of the ROC of Volume, we can use OBV or the MACD of OBV to identify when volume has reached a point where we should start looking for viable opportunities.

We’re also looking at different attributes to maximize portfolio performance:

1. Profit Factor Vs. Percent Profitable
2. Profit Factor Vs. Net Profit

In particular, and as stated above, we’re looking for ways to exploit the trade-off between performance metrics. Ultimately, we’re looking at ways to optimize strategy performance (profit factor, net profit and the percentage of profitable trades). The goal is to use the performance trade-off among instruments (high profit factor *or* high net profit, high profit factor *or* high percentage of profitable trades) to diversify the portfolio rather than just the positive or negative correlation of net profit.

Personally, I’m also looking at a way to use support and resistance lines to identify horizontal areas of value. I’m currently looking at MAX/MIN and other channel indicators. I’ll also be looking at pivots like Woodies, Fibonacci and Camarilla.

Finally, one of our subscribers thinks that our strategies might perform better in the night session (EST) so I’ll let you know if we find anything.

If you have any questions, suggestions or feedback for us, let me know. Our next strategy will be published on Sept. 15

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

## **Download Strategy 53 for NinjaTrader 8 (C#):**

### [Strategy 53](../../../downloads/gdrive/copy-of-strategy53__18hPQQFPgHbmaecvL-nbgwEYmcpiVg_C5/Copy%20of%20Strategy53.zip "source: https://drive.google.com/file/d/18hPQQFPgHbmaecvL-nbgwEYmcpiVg_C5/view?usp=share_link")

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
- **Backtest Risk Score** - The backtest risk score is a score we give each strategy as an assessment of backtest risk. Backtest risk is a function of negative slippage. Slippage is any deviation from the backtest results. Ideally, we want a backtest score of 1, but certain factors like volatility, net income per trade and the amount of time the trade stays in the market can increase the score. Strategies with a high backtest score may need additional help to work in live simulated trading. For example, adding a limit order or increasing the frequency on the data series can help.

---

💬 [2 comments](comments.md)
