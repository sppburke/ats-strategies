---
title: 'Automated Trading Strategy #4'
subtitle: 'Strategy #4 made over $20K last year.'
date: '2021-01-14'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-4
slug: automated-trading-strategy-4
post_id: 31499918
type: newsletter
section: Newsletter
audience: everyone
entitlement: full
source: internet-archive
deleted_upstream: true
archived_snapshot: https://web.archive.org/web/20210506165505/https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-4
snapshot_date: '2021-05-06'
authors:
- Celan Bryant (CB)
strategies:
- '4'
comments: 0
description: 'Strategy #4 made over $20K last year.'
cover_image: images/0c06a5a9-1625-4e92-a948-080ed58adc3f_1234x695.png
---

# Automated Trading Strategy #4

*Strategy #4 made over $20K last year.*

> [Saved copy](https://web.archive.org/web/20210506165505/https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-4) · 2021-01-14 · Newsletter · free

> **Deleted from the site.** This post no longer exists on Substack (its address returns 404). The text below is the Internet Archive's saved copy of 2021-05-06, which shows the whole post as it then was.

*Risk Disclaimer: There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance, but there are no guarantees that this performance will continue in the future.*

---

For an overview of what we do, click [here](../2021-01-02-coming-soon/index.md).

## Backtest Results based on 1 year of trades

![](images/ba1dae77-4786-4bd3-987a-58530b76e6f0_721x174.png)

*\* Assumes no commission*

## **Strategy #4 Description:**

Strategy #4 uses the MACD indicator and the Average Directional Index (ADX).

Enter Long - When MACD (MACD plot) crosses above MACD (Avg plot)

AND, when ADX is greater than 25

AND, when ADX two bars ago is less than ADX

AND, only trades between 2am and 3pm.

Enter Short - When MACD (MACD plot) crosses below MACD (Avg plot)

AND, when ADX is greater than 25

AND, when ADX two bars ago is less than ADX

AND, only trades between 2am and 3pm.

*Use 14 as the period for ADX.*

*For MACD, use 26 as the Slow parameter, 9 for Smooth, and 12 for fast.*

**You can test the strategy by duplicating backtest results.**

An example of how the strategy works is below.

![](images/33147ac1-ed10-46e1-b110-2eb2752d1967_1234x695.png)

---

## **Download Strategy #4 for NinjaTrader 7: [Click Here](https://drive.google.com/file/d/1GIb3UvXXly84airT7nspQGQDpDz_3-Zl/view?usp=sharing)**

*Note: Download links are changed monthly.*

*****Strategies are available for download in Ninjatrader 7 only but you can duplicate the strategy on all platforms based on the strategy description above*****

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download file from GoogleDrive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*

![](images/ed415c2e-7ded-4fe5-b3d9-25ef6cf05e2c_1221x343.png)

1. *From the Control Center window in Ninjatrader 7, select the menu: File> Utilities> Import Strategy.*
2. *Select the downloaded .zip file.*
3. *NinjaTrader will then confirm if the import has been successful.  \*

**All strategies have the following attributes:**

1. Only work with a certain data series type and value (**Range, 36**)
2. Are based on trading the most recent *NQ futures contract*
3. Are based on trading 1 contract, but you can use as many contracts as you want by changing the parameters in the strategy. **Please contact me directly for help with this.**

If you've never used/run a strategy in NinjaTrader 7, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt7/?running_a_ninjascript_strategy.htm).

## **How to compare strategies**

We like to look at two sets of metrics when comparing strategies:

1) Backtested results for the first 1,000 trades

2) Backtested results for 1 year

Both perspectives provide a way to confirm the performance of the strategy.

And, keep in mind, March was a wild ride in 2020.

Within each perspective, it's important to look at the # of days the strategy was employed, the max drawdown throughout the life of the backtest, the profitability of the strategy over the given time frame and the average profit per day (see below for performance metrics). The right strategy depends on your risk profile. Those with a lower risk profile should focus on strategies with a lower drawdown.

We will continue to provide analysis for strategy comparison for all subscribers.

## Backtest Results based on ~1,000 trades

![](images/17926c9a-1b67-4be5-b640-fb7345ff895f_722x173.png)

*\* Assumes no commission*

## Backtest Results based on 1 year of trades

![](images/ba1dae77-4786-4bd3-987a-58530b76e6f0_721x174.png)

*\* Assumes no commission*

*Strategy Performance is updated on a monthly basis. New strategies will be added every month.*

Column Definitions:

- **Strategy** - The name of the strategy.
- **Trades** - The number of trades used in the backtest to analyze performance. Our goal is ~1,000 trades for comparison.
- **Start date**- The beginning date of the backtest.
- **End date** - The ending date of the backtest.
- **# of days** - The number of days in the strategy.
- **Drawdown** - This refers to the maximum drawdown statistic, which provides you with information regarding the biggest decrease (drawdown) in account size experienced by the strategy. Drawdown is often used as an indicator of risk.

  *Drawdown = single largest Drawdown*

  As an example, your account rises from $25,000 to $50,000. It then subsequently drops to $40,000 but rises again to $60,000. The drawdown in this case would be $10,000 or -20%. Take note that drawdown does not necessarily have to correspond with a loss in your original account principal.
- **Profit** - The net profit made on the strategy for the backtest.
- **#trades per day** - The average number of trades made per day using the strategy.
- **Profit / Day** - The average profit made per day.
- **Profit / Trade** - The average profit made per trade.
- **Lowest daily new profit** - The worst performing day of the strategy in the backtest.
- **Highest daily net profit** - The best performing day of the strategy in the backtest.

**If you have any issues, please contact me at** automatedtradingstrategies@substack.com**.**\
