---
title: 'Automated Trading Strategy #54 '
subtitle: Based on a one year backtest, profit factor for Portfolio 54e is 4.93, average weighted profit factor is 8.76, total net profit is $201,823 and ~66% of trades are profitable.
date: '2022-09-16'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-54
slug: automated-trading-strategy-54
post_id: 73391625
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '54'
wordcount: 2249
comments: 2
reactions: 1
description: Based on a one year backtest, profit factor for Portfolio 54e is 4.93, average weighted profit factor is 8.76, total net profit is $201,823 and ~66% of trades are profitable.
cover_image: images/6e6dc1fa-518b-4996-8efb-4209c658f1cc_1108x527.png
downloads:
- file: downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx
  source: https://docs.google.com/spreadsheets/d/18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/edit?usp=sharing
---

# Automated Trading Strategy #54 

*Based on a one year backtest, profit factor for Portfolio 54e is 4.93, average weighted profit factor is 8.76, total net profit is $201,823 and ~66% of trades are profitable.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-54) · 2022-09-16 · Strategy Descriptions · paid subscribers

*There is no guarantee that any strategy will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. **Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent performance chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Strategy 54 is not included in the performance chart since it is a portfolio theory and data points are not comparable. We will be testing the theories on the virtual server and will provide updates via the Mudder Report.

![](images/a5ade3b7-5f01-4996-b84a-d435ba0ba034_1973x731.png)

*Click on the table to enlarge.*

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

Today, we’re introducing Strategy 54, which is really is a list of six portfolios.

### Portfolio Theories

This strategy is different from all others because we’ve made a breakthrough of sorts. For the first time, we’re starting to see performance models that are worthy of the holy grail list of attributes we first set out with on this journey.

Using our master list of more than 300 strategy variations (g-drive download provided below), we created several portfolios based on different indicators of performance. The master list has been optimized **based on time series, not indicator**. While optimizing on indicator leads to overfitting, optimizing on time series helps to find the best path. I’ll provide a link to this master list for subscribers below.

The following attributes were used to help filter the master list:

- **profit factor greater than 2 —** While percentage profitable and net profit are also important, profit factor is the most comprehensive in that it provides insights about both profitability and risk. A strategy could have a high percentage of profitable trades without making a profit. Likewise, a strategy could have a high net profit, but a profit factor of only 1.05.
- **minimum trade count of 20 trades per year —** The primary sacrifice for a portfolio with a high profit factor is a low trade count. So we are requiring a trade count of at least 20 in the filter.

We have created 6 different portfolios from the strategy variations in the final master list that can be used at various points in the life of the portfolio. The annual backtest results for each portfolio are below:

- **Portfolio 54a** - $626K net income, 1.44 profit factor, 1.51 weighted average profit factor, 3231 trades
- **Portfolio 54b** - $119K net income, 3.71 profit factor, 9.57 weighted average profit factor, 229 trades
- **Portfolio 54c** - $124K net income, 2.50 profit factor, 2.64 weighted average profit factor, 167 trades
- **Portfolio 54d** - $313K net income, 3.08 profit factor, 6.18 weighted average profit factor, 832 trades
- **Portfolio 54e** - $201K net income, 4.93 profit factor, 8.76 weighted average profit factor, 535 trades
- **Portfolio 54f** - $47K net income, 4.14 profit factor, 18.44 weighted average profit factor, 364 trades

None of these portfolios trades more than 1 contract per instrument at a time. If we added our 5 contract risk management system to these portfolios it would greatly improve net income. The risk management system was first introduced in [Strategy 45](../2022-03-16-automated-trading-strategy-45/index.md) and can be applied here as well.

Each Portfolio table below provides the ATS Strategy Number (*click [here](../2021-08-06-strategy-descriptions/index.md) for links to all strategies)* and instrument type needed to create the results of the portfolios listed above. Also note that the column titled “Parameters” is where you find the time series. The **first number** **in the Parameters column** is the time series for running the strategy.

**Portfolio 54a:** The following is a portfolio that is based on maximizing **net profit** from 9/1/2021 to 9/2/2022:

![](images/98e88df0-28f0-4fdb-b104-2cbcbd043c88_1109x113.png)

*Portfolio 54a - Net Income*

For some traders, this is the ideal portfolio. This tiny portfolio of four strategies has a total net profit of $626K for the year, but profit factor is 1.44 and average weighted profit factor is 1.51, which isn’t bad, but it’s lower than what we’re looking for. This is a portfolio we might come back to after making money on a portfolio with a higher profit factor.

**Portfolio 54b:** The following portfolio is based on the number of profitable trades the strategy has compared to unprofitable trades:

![](images/b08a0bb5-6c38-4a11-bc8f-6b013ee5a7d4_1111x208.png)

*Portfolio 54b - % Profitable Trades*

For some traders, this is the ideal portfolio. This portfolio makes trades that are profitable roughly 78% of the time on average. It makes $119K in net income on roughly 229 trades. It has a profit factor of 3.71 as well as an average weighted average profit factor of 9.57. Total max drawdown for the SI contract is rather large, but manageable.

**Portfolio 54c:** This is a portfolio based on the two strategies in the master list with the highest net profit and profit factor. It is rare to find both in a strategy:

![](images/f89f9319-d3f1-46db-8e42-31dad7fd5064_1110x67.png)

*Portfolio 54c - High Net Income/Profit Factor*

**Portfolio 54d:** This portfolio contains a list of the best strategy for each instrument. It only includes strategies with a profit factor greater than 2 and at least 20 total round trades for the year. It made $313K for the year, with a profit factor of 3.08, and a weighted average profit factor of 6.18.

![](images/6e6dc1fa-518b-4996-8efb-4209c658f1cc_1108x527.png)

*Portfolio 54d - Profit Factor > 2*

**Portfolio 54e:** This portfolio contains a list of the best strategy for each instrument as well, but it only includes strategies with a profit factor **greater than 3 and at least 20 total round trades for the year:**

![](images/056835db-6a96-4d44-9fd4-19fb572b63b3_1122x409.png)

*Portfolio 54e - Profit Factor > 3*

There are 17 strategies in this portfolio.

- The portfolio made a total of 535 round trades in the backtest period from 9/01/2021 to 9/01/2022.
- All strategies in this portfolio have a profit factor higher than 3. The profit factor is 4.93, and the average profit factor for the entire portfolio is **8.76** on a weighted average basis.
- Total net profit is $201,823.
- On average, 66% of trades are profitable.
- Total max drawdown is -$22K. The likelihood of all strategies reaching max drawdown together is very low, especially considering the portfolio as a whole has a profit factor of 4.93, which means it makes nearly 5x more than it loses.

We do not plan on using all 17 strategies. Like a team of soccer players, your role as coach is to play your best players on any given day. How well your players are doing should be based on their play at practice in the prior week. Likewise, we’ll be looking at the most recent live trades from the prior week. In particular, we’ll be comparing live results with backtest results. All strategies that perform as well as or better than the original portfolio backtest can play ball.

But what happens if 15 players are ready to play? How do you decide who to play first? I want to play the strategy that made the most trades; I want to play the player that made the most plays. Remember, the primary sacrifice for a portfolio with a high profit factor is a low trade count. So, you’ll want to focus on the strategies that have been most active.

What we want to avoid is a portfolio that triggers all 17 strategies to trade at the same time. This is something I’ll be able to track with the live simulated results, but unless the instruments are all highly correlated (which they aren’t) AND from the same strategy and/or time series, this is highly unlikely.

**Portfolio 54f:** Another area that gets more complicated with portfolio analysis is max drawdown. We know what the max drawdown is for each strategy, but not for the portfolio as a whole. The reason it’s not correct to just sum the max drawdown for all strategies with the portfolio is that these strategies are running concurrently. The hope is a cash flow profile characterized by a steady increase in net profit, where the rare draw-downs of one strategy are covered by the positively skewed profitability of all other high profit factor strategies.

With this in mind, there’s one more portfolio I want to look at. It made $47K in net profit, but the collective max drawdown is only -$4K. Indeed, **none** of the strategies in this portfolio have an annual drawdown less than -$1K. Portfolio 54f has a profit factor of 4.14, a weighted average profit factor of 18.44, and 70% of its trades are profitable. Profit isn’t as high, but drawdown (the most the strategy has ever declined from a high) is extremely low, which greatly lowers your risk.

![](images/fd6fd5ea-77a3-4cb7-8ba7-fabe7f9b06c5_1127x255.png)

Now the question is: which portfolio do you start with?

You could make an argument for running any one of these portfolios first: in particular Portfolio 54e and 54f. Portfolio 54e focuses on a high profit factor strategy, which leaves a lot of room for error, while Strategy 54f focuses on minimizing drawdown. As the cumulative net income of the account increases, you can switch to a portfolio like Portfolio 54a. It has a much higher max drawdown, but it also makes 12x the net income of Portfolio 54f.

---

### Strategy 54 Download

There is no specific strategy to download for this strategy. The strategy is in the portfolio selection process rather than the actual strategy. However, I would like to share the master list we used to make that selection process with you below. Click on the link below to download the master list.

[Master List Download](../../../downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy%2054%20-%20Master%20Strategy%20List.xlsx "source: https://docs.google.com/spreadsheets/d/18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/edit?usp=sharing")

Strategy downloads can be found in the Strategy Description for each strategy. For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

### **Strategy Development: What’s Next?**

In addition to creating portfolios for use with a certain level of net income, there’s also an opportunity to enhance the selection process by matching up complementary cash flows. In particular, I’m looking for strategies that create cash flows triggered by certain markets. So a highly volatile contract like NQ is going to do well with a strategy that focuses on finding trade opportunities during market extremes, whereas a less volatile contract might not have any trades at all. This kind of selection process requires a deeper knowledge about the mechanics of each strategy. We’ll talk more about this in Strategy 55. I know some of you are looking to create this strategy with the use of a smaller account so we’re also going to apply this process to micros for Strategy 56.

If you have any questions, suggestions or feedback for us, let me know. Our next strategy will be published on October 1.

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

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
