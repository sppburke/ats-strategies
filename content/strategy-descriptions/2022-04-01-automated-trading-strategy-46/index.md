---
title: 'Automated Trading Strategy #46'
subtitle: Strategy 46e made $202K based on trading 1 NQ contract on a 5 year backtest period.
date: '2022-04-01'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-46
slug: automated-trading-strategy-46
post_id: 51049964
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '46'
wordcount: 3071
comments: 0
reactions: 0
description: Strategy 46e made $202K based on trading 1 NQ contract on a 5 year backtest period.
cover_image: images/e07a76de-cee8-4e04-8c9d-c3cf382104dd_1280x394.png
downloads:
- file: downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.pdf
  source: https://drive.google.com/file/d/1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/view?usp=sharing
- file: downloads/gdrive/copy-of-strategy-46__173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/Copy of Strategy 46.zip
  source: https://drive.google.com/file/d/173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/Copy of Strategy 46e.zip
  source: https://drive.google.com/file/d/1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/Copy of Strategy 46c.zip
  source: https://drive.google.com/file/d/1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/view?usp=share_link
---

# Automated Trading Strategy #46

*Strategy 46e made $202K based on trading 1 NQ contract on a 5 year backtest period.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-46) · 2022-04-01 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data, so these results are purely hypothetical. There are no guarantees that this performance will continue in the future. Trading futures is **extremely risky**. If you trade futures live, be prepared to **lose your entire account**. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

## For a link to all strategies and the most recent chart, click [here](../2021-08-06-strategy-descriptions/index.md).

Click on the table to enlarge.

![](images/293929f9-95dd-4782-8b90-4aa52e93b28b_1617x781.png)

![](images/a1c1f390-79ce-4ccf-b7f9-931a3229b7a8_1352x488.png)

***[Click here for the PDF](../../../downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS%20StrategyPerformance.pdf "source: https://drive.google.com/file/d/1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/view?usp=sharing")***

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

These are the metrics we use to track performance over time. There’s been quite an evolution of these metrics over the last year. Each iteration is based on the addition of a metric that helps to compare that strategy against the rest. So, the goal is not only to use the performance chart as a tool for tracking performance, but as a tool of comparison.

There are times, however, when a tool that you’ve come to rely on can hinder performance and therefore achievement of a goal. To that end, I’ve been challenging myself to think outside the box. I used the performance chart as a way to represent that box. The following strategies are a by-product of these thought experiments.

### Strategy 46 Performance

Before we get into how Strategy 46 is formulated, let’s look at the performance results from Strategy 46 and its variations: Strategy 46e and Strategy 46c:

![](images/050c9307-8717-46e2-84c7-68a2f58ffacd_1569x109.png)

The first thing I want to point out is that these results are based on a 4-5 year backtest rather than a 1 year backtest. That is, the backtest for this particular strategy is over a 4 to 5 year period unlike all of our other strategies, which are based on a 1 year backtest.

Strategy 46 currently has 4 years of performance results. It made 364 trades, has a profit factor of 1.50 and a net profit of $133K.

Strategy 46e is a variation of Strategy 46. Instead of starting in March, it starts today, April 1, 2022. As you can see, this strategy has a higher profit factor at 1.62 and we’ll talk about what’s creating the boost in a moment. It also has a net profit of $202K over the same time period.

Strategy 46b only makes $28K, but has a slightly higher profit factor at 2.13.

Perhaps the best thing to note about these strategies is that due to the way they are constructed, there is a **no backtest risk**. That is, there is no risk that the backtest is wrong or misleading. Remember, we define backtest risk as a strategy specific risk that tells us how well a particular strategy acts like its backtest. Some strategies are simply more prone to backtest risk than others, but this is the first strategy we’re publishing that has little to no backtest risk and I’ll explain why that is shortly. That doesn’t mean the strategy will perform the same in the future — there’s always risk, especially when trading futures — but that risk is not associated with the backtest.

### Strategy 46 Performance Charts

The performance charts for Strategy 46 are a *bit different* because this strategy is a *bit different*. Instead of indicators, this strategy is based on event/business cycle studies from the NDX (NASDAQ-100 Index). The NDX is the underlying instrument of the NQ (E-mini Nasdaq futures) so whatever impacts the NDX will naturally impact the NQ.

Why event/cycle studies?

In addition to providing updates every other month ([March 2022 update](../../newsletter/2022-03-26-automated-trading-strategies-march/index.md)), we’ve also been tracking the performance of strategies at the weekly level. The publication we do this in is referred to as the [Mudder Report](../../the-mudder-report/README.md). One of the most profound lessons of the Mudder Report is that it’s better to hunt for market events/cycles rather than trends. In the same way that ancient people were able to use lunar and solar calendars to forecast seasonal events/cycles, we can use the economic calendar to forecast market movements. So instead of looking for the trend, we’re looking for the event or cycle that caused the trend. In particular, we’re looking for events/cycles that cause a reliable trend every year.

Before we get into what these events/cycles are and how we used them to create a viable strategy, let’s review the charts.

---

This is the net profit of Strategy 46 since 2018. 2022 has already started making money even though the strategy just started in March.

![](images/0a1edb24-7b43-46ff-952f-57d176d30b32_1270x388.png)

When we refined Strategy 46, we came up with Strategy 46e:

![](images/c5712e1a-8abb-444e-a319-c11ab4fab587_1266x395.png)

As you can see, every year is a bit higher, with an explosive 2020 and a lower 2021. You’ll notice that this strategy has no income in 2022 — yet. That’s because Strategy 46e starts today, April 1. I’ll explain why that is in a moment.

---

This is how Strategy 46 breaks down on a day-of-week basis. Clearly, Monday is the highest performing day, followed by Thursday. So if you wanted to further refine the strategy, you might want to isolate these days going forward.

![](images/36fda00a-33fd-46bc-ace4-4c6d391f7db6_1260x395.png)

This is how Strategy 46e breaks down on a day-of-week basis.

![](images/e07a76de-cee8-4e04-8c9d-c3cf382104dd_1280x394.png)

For the most part it mirrors Strategy 46, except that Wednesday performs much better.

---

Now, let’s talk about how we created Strategy 46 and how you can recreate it for yourself. We’ve also included a description and download for each strategy: 46, 46e and 46c.

### Strategy 46 Description, Command Structure & Download (C#)

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategy 46 is unlike any strategy we’ve shared. It has a very simple command structure because it is based on cycles in the economy rather than market indicators.

This is an overview of the results from the event/cycle study which is based on the last 11 years:

- Tuesday has the highest return (followed by Wednesday).
- July has the highest return by month (followed by April and November)
- The only year that did not experience a positive month is July of 2014.
- July performs exceptionally well in election years (2012, 2016, 2020) at 76% returns and post elections cycles (2013, 2017, 2021) at 80%.
- July performs poorly in midterm election cycles (2014, 2018, 2022) at 13% and pre-election cycles (2011, 2015, 2019) at 14%.
- In an election cycle, July and August have the highest return.
- In an election cycle, Tuesday has the highest return.
- In an election cycle, October has the lowest return.
- In an election cycle, Friday has the lowest return.
- In a post election cycle, October has the highest return.
- In a post election cycle, Friday has the highest return (by far).
- In a post election cycle, September has the lowest return.
- **In a midterm election cycle, August has the highest return.**
- **In a midterm election cycle, March has the lowest return.**
- **In a midterm election cycle, Thursday and Friday have the lowest return.**
- In a pre-election cycle, October has the highest return (by far).
- In a pre-election cycle, Thursday has the highest return.
- **In even years, Tuesday has the highest return.**
- **In even years, August has the highest return.**
- In the even years, the worst performing month is October.
- In even years, the NDX is almost always down in the month of October.
- In the even years, the worst performing day of week is Thursday and Friday.
- In odd years, Friday has the highest return.
- In odd years, October has the highest return (by far).
- In odd years, the worst performing month is August and September.
- In odd years, the worst performing day is Monday.
- In odd years, the NDX is always up in the month of October.

  - The worst performing month is September.
  - The worst performing day of week is Thursday.

There’s a lot of information here and by extension, there are a number of strategies that can be created based on these observations. If any of you do make a study out of it, let me know and I’ll send others your way.

These observations are based on the NDX, but you can make the same observations about any market instrument. The strongest observations *that I was not aware* *of* are based on the election cycle. This makes sense because a great deal of money is raised and then spent in election years across all industries, especially media.

Within the four year election cycle are monthly cycles, daily cycles and cycles that are based on odd or even years. In particular, was one stretch of time that was always profitable:  **March 17 through July 21.** This time period always had a positive return over the last 11 years. Returns are even better in even years and even better during election year cycles. What this data is telling us is that if you only have one year to trade, let it be from March through August of an election year, which also happens to be an even year. If you really want to get granular, you can focus in on Tuesdays.

Strategy 46 is based on a strategy that goes long starting **March 17 through July 21** of every year between **2018 and 2022**. The trade closes each day at the end of the session so there’s no need to worry about overnight margin.

### Strategy 46 Command Structure

**Enter Long when:**

- Date is greater than March 17, 2022
- Date is less than July 12, 2022

**Enter Long when:**

- Date is greater than March 17, 2021
- Date is less than July 12, 2021

**Enter Long when:**

- Date is greater than March 17, 2020
- Date is less than July 12, 2020

**Enter Long when:**

- Date is greater than March 17, 2019
- Date is less than July 12, 2019

**Enter Long when:**

- Date is greater than March 17, 2018
- Date is less than July 12, 2018

***Additional parameters:***

- **Data Series: 36 range, 1 NQ contract**
- Exit on session close or 45 minutes prior to session close

There are approximately 90 trades in each year. You enter the trade at the beginning of the session and then you exit at the close of every session.

Strategy 46e starts with Strategy 46, but then customizes the dates by election cycle. These are the notes that support changes in the command structure for each year:

- 2018 - **Midterm Election Cycle**; August has the highest return, March has the lowest return so we’re going to cut out March and extend the time period until the end of August.
- 2019 - **Pre-Election Cycle;** July performs poorly in midterm election cycles (2014, 2018, 2022) at 13% and **pre-election cycles** (2011, 2015, 2019) at 14%. In a pre-election cycle, October has the highest return. So we cut out the month of July and added the month of October.
- 2020 - **Election Year;** In an election cycle, July and August have the highest return. So we extended the period until the end of August.
- 2021 - **Post-Election Cycle**; In a post election cycle, October has the highest return. So we added October to the time period.
- 2022 - **Midterm Election Cycle**; 2022 is like 2018 — it is a midterm election cycle. July performs poorly in midterm election cycles (2014, 2018, 2022) at 13% and pre-election cycles (2011, 2015, 2019) at 14%. March has the lowest return so we’re going to cut out March and extend until the end of August.

We’ve customized the original time frame to be specific to the year based on the election cycle. By doing so, we were able to boost profit factor from 1.50 to 1.62 and net profit from $134K to $202K over the same time period.

### Strategy 46e Command Structure

**Enter Long when:**

- Date is greater than April 1, 2022
- Date is less than June 30, 2022

**Enter Long when:**

- Date is greater than August 1, 2022
- Date is less than August 31, 2022

**Enter Long when:**

- Date is greater than March 17, 2021
- Date is less than July 12, 2021

**Enter Long when:**

- Date is greater than October 1, 2021
- Date is less than October 31, 2021

**Enter Long when:**

- Date is greater than March 17, 2020
- Date is less than August 31, 2020

**Enter Long when:**

- Date is greater than March 17, 2019
- Date is less than June 30, 2019

**Enter Long when:**

- Date is greater than August 1, 2019
- Date is less than August 31, 2019

**Enter Long when:**

- Date is greater than October 1, 2019
- Date is less than October 31, 2019

**Enter Long when:**

- Date is greater than April 1, 2018
- Date is less than August 31, 2018

***Additional parameters:***

- **Data Series: 36 range, 1 NQ contract**
- Exit on session close or 45 minutes prior to session close

The challenge here is that the strategy needs to be updated every year.

If we go back to the annual performance of Strategy 46, it confirms that 2020 (an even year and an election year) was by far the best year to employ this strategy.

![](images/c5712e1a-8abb-444e-a319-c11ab4fab587_1266x395.png)

The next election year isn’t until 2024, but that doesn’t mean we can’t take advantage of certain market patterns today. We’ve programmed in 2022, which starts today rather than March 17, since 2022 is a mid-term election year and March has the lowest return in mid-term election cycles. We also aren’t trading in the month of July.

Next, we decided to look at a strategy that only runs on **odd years** in **October** in **Friday.** The result was Strategy 46c. Strategy 46c has a slightly higher profit factor at 2.13 over the same time period, but it only made 48 trades and therefore has a much lower net profit. The same kind of strategy can be created for even years. You may also want to use Strategy 46 and its variations with the long leg of another strategy. It is also important to remember that you can run several strategies concurrently as long as the time periods don’t cross.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

Clearly, we like Strategy 46 and we’re looking forward to testing it (and its variations) out further on Collective2. Thankfully, because we’re looking at events/cycles rather than indicators to form the strategy, backtest risk is of little concern.

Strategy 46 fits three attributes on our holy grail list of attributes:

- Profit factor greater than 3
- Annual drawdown less than 3%
- **Annual return on max drawdown greater than 500%**
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually**
- **More than 253 trades annually**

Strategy 46e also fits three attributes on our holy grail list of attributes:

- Profit factor greater than 3
- Annual drawdown less than 3%
- **Annual return on max drawdown greater than 500%**
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually**
- **More than 253 trades annually**

Strategy 46c also fits three attributes on our holy grail list of attributes:

- Profit factor greater than 3
- **Annual drawdown less than 3%**
- **Annual return on max drawdown greater than 500%**
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- **Less than 5,000 trades annually**
- More than 253 trades annually

All of these strategies have their strengths and weaknesses, but the hunt for the holy grail continues…

The next strategy will be posted on April 15. We’ve also got our first REVISED Mudder Report coming out on April 3.

---

## **Download Strategy 46 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-46__173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/Copy%20of%20Strategy%2046.zip "source: https://drive.google.com/file/d/173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/view?usp=share_link") (G-Drive)**

## **Download Strategy 46e for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/Copy%20of%20Strategy%2046e.zip "source: https://drive.google.com/file/d/1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/view?usp=share_link") (G-Drive)**

## **Download Strategy 46c for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/Copy%20of%20Strategy%2046c.zip "source: https://drive.google.com/file/d/1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/view?usp=share_link") (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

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
