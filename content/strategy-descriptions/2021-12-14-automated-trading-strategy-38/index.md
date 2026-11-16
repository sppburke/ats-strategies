---
title: 'Automated Trading Strategy #38'
subtitle: Strategy 38 made $48K in the last 12 months. It has a Profit Factor of 1.76 and an annual drawdown of only 2.35%
date: '2021-12-14'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-38
slug: automated-trading-strategy-38
post_id: 45429634
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '38'
wordcount: 1566
comments: 0
reactions: 1
description: Strategy 38 made $48K in the last 12 months. It has a Profit Factor of 1.76 and an annual drawdown of only 2.35%
cover_image: images/adad9275-ecc3-49ad-ab5b-7646e292fc4e_700x700.png
downloads:
- file: downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/Copy of Strategy 38.zip
  source: https://drive.google.com/file/d/15wSVKD_794_jFszVjuUiLkYGd48eLZOl/view?usp=share_link
---

# Automated Trading Strategy #38

*Strategy 38 made $48K in the last 12 months. It has a Profit Factor of 1.76 and an annual drawdown of only 2.35%*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-38) · 2021-12-14 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account. We recommend **using our strategies in simulated trading** until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/ee2ab138-b4cc-48da-97e8-4a0aeac3c802_1288x852.png)

**Scroll to the bottom for Column Definitions*

## **Strategy #38 Description:**

Strategy 38 is the same as [Strategy 37](../2021-12-03-automated-trading-strategy-37/index.md). It is based on trends using the inverse relationship of two futures contracts. In general, the stronger the trend, the better the profit factor.

Profit factor is calculated by dividing gross profit by gross loss. For our purposes, the holy grail of automated trade strategy has a profit factor of 3x. Strategy 37 has a profit factor of 1.68, which means that the ratio of gross profit to loss is 1.68. In other words, the strategy made 1.68 times more money than it lost during the period. Strategy 38 has a profit factor of 1.76 and made $48K from 11/01/2020 to 11/01/2021.

From a description perspective, Strategy 38 is almost the same as Strategy 37 except for one minor change which I’m going to discuss now.

<!-- paywall-break: everything below was behind the subscriber paywall -->

Instead of using gold futures, we’re using bond futures. Both have an inverse relationship with the Emini NASDAQ futures contract (NQ), but as we suspected, bond futures are cleaner. That is, there’s not as much noise/headwind.

Strategy 38 uses the following indicators:

- nbarsup
- nbarsdown

It also uses 2 different futures contracts and time periods:

- Bond futures contract (6B) - 9 range
- NASDAQ futures contract (NQ) - 36 range (default data series)

We’re also going to use a stop loss and take profit:

- Stop loss: 50
- Take profit: 550

This strategy also has several variables which we’ve set as follows:

- Barsuplong = 7
- Barsupexitbond = 7
- Barsdownshort = 9
- Barsdownexitbond = 3

These are the levers of trend strength.

Each unit refers to a bar. So a Barsuplong of 7 means 7 consecutive increasing bars in a row.

The following variables are used for long and short **entry commands:**

- *Barsuplong* is the trend strength (number of bars) needed to trigger a long order.
- *Barsdownshort* is the trend strength (number of bars) needed to trigger a short order.

The higher the bars, the higher the trend strength required for entry. You can increase trend strength by increasing the bar count using these two variables.

The following variables are used for **exit commands:**

- Barsupexitbond is the trend strength (number of bars in the 6B contract) needed to exit the strategy the long order.
- Barsdownexitbond is the trend strength (number of bars in the 6B contract) needed to exit the strategy the short order.

For exit commands we are more concerned with speed rather than trend strength so we’re using a shorter data series (9 range instead of 36 range). We’re also using the inverse relationship between 6B and NQ to trigger the exit command instead of the NQ contract.

This is the strategy—

**Enter Long:**

- When the number of consecutive bars going up = Barsuplong = 7
- For ninjatrader, this is the ***nbarsup*** indicator.
- Use default data series

**Exit Long:**

- When the number of consecutive bars going up = Barsupexitbond = 7
- 6B data series (9000 tick)

**Enter Short:**

- When the number of consecutive bars going down = Barsdownshort = 9
- For ninjatrader, this is the ***nbarsdown*** indicator.
- Use default data series

**Exit Short:**

- When the number of consecutive bars going down = Barsdownexitbond = 3
- 6B data series (9000 tick)

**Default Data Series: See performance chart; since this strategy has two data series it might have less accurate backtest results. The contracts within the strategy (GC) also need to be updated to the most recent front month.**

**No exit on close**

***Update: We no longer use range as it is difficult for the simulation to recreate accurately which results in a large discrepancy between the backtest and real-time results. Please see the most recent performance chart for the recommended data series. Embedded data series have been changed from 36 range to 3600 tick.***

**You can test the strategy by duplicating backtest results.*\

---

## **Download Strategy 38 for NinjaTrader 8 (C#): [Click Here](../../../downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/Copy%20of%20Strategy%2038.zip "source: https://drive.google.com/file/d/15wSVKD_794_jFszVjuUiLkYGd48eLZOl/view?usp=share_link") (G-Drive)**

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

This is what the strategy looks like in chart form. It makes on average 1.22 trades per day, and has an average net profit of $193 per day or $158 per trade.

![](images/c4a5ae2f-5420-4ad9-9104-2940acaae38f_1636x707.jpg)

---

This is the cumulative profit of Strategy 38 over a 1 year period (11/1/2020 - 11/1/2021). It never falls lower than $1,500, but this is due to timing (when you start the strategy) more so than anything else.

![](images/0f23cc8c-02bc-455e-9723-855d6b424cb2_1768x338.jpg)

---

This is how the strategy breaks down on a day-of-week basis. Unlike Strategy 37, where Tuesday is the best day to enter, Wednesday looks like the best day to enter with Strategy 38.

![](images/ee42fb31-d47d-4618-8ecd-0652df6f3e68_1767x333.jpg)

---

This is a chart of the strategy by hour of day. Keep in mind, this strategy does not close at the end of the day. The average time in the market for each trade is approximately 139 minutes. The longest flat period is ~10 days.

![](images/156be87f-8430-468c-ab70-586d7f37dd79_1765x331.jpg)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Clearly, we like this strategy. It performs better than Strategy 37 and has a slightly lower drawdown.

This strategy fits much of our criteria for the holy grail of automated trade strategy, and has a **drawdown of only 2.35%.** We’ve defined the holy grail of automated trade strategy as having the following attributes:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

At present, Strategy 38 only meets 4 out of 7 our criteria, but we’re looking at other ways to improve performance. There are several different settings on the nbars up indicator that we played with.

- If bar down or up is enabled, each bar’s close must be higher than the open.
- If lower high or higher high is enabled it means that consecutive lower highs/lows and higher highs/lows is required.

![](images/b992102a-e904-4495-95e7-46326b878040_702x506.jpg)

All three should increase trend strength, but the only way to know is to backtest each. **We did, and our suspicions were right**. All three options added to trend strength. We’re still in the process of looking at the impact of using ticks as a data series for exit commands, the impact of timing, limit orders and a more surgical exit command like ‘exit on the close price of the previous bar’.

We like this strategy, and will continue to build on its strong entry command, but **the hunt continues.**

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

*Column Definitions:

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
