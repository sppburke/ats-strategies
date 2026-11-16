---
title: 'Automated Trading Strategy #64'
subtitle: 'This portfolio has a backtested win rate of 100% on 1,266 trades over a one year period from March 1, 2022 to March 1, 2023. It made $15K and used 6 different micro futures instruments. '
date: '2023-03-16'
updated: '2023-04-08'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-64
slug: automated-trading-strategy-64
post_id: 108231421
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '64'
wordcount: 1261
comments: 3
reactions: 1
description: This portfolio has a backtested win rate of 100% on 1,266 trades over a one year period from March 1, 2022 to March 1, 2023. It made $15K and used 6 different micro futures instruments.
cover_image: images/photo-1607296393394-6e25d0fc15cc-a52149fb57.jpg
downloads:
- file: downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/Strategy 64a.zip
  source: https://drive.google.com/file/d/1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/view?usp=share_link
- file: downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/Strategy 64b.zip
  source: https://drive.google.com/file/d/1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/view?usp=share_link
- file: downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/Strategy 64c.zip
  source: https://drive.google.com/file/d/14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/view?usp=share_link
---

# Automated Trading Strategy #64

*This portfolio has a backtested win rate of 100% on 1,266 trades over a one year period from March 1, 2022 to March 1, 2023. It made $15K and used 6 different micro futures instruments.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-64) · 2023-03-16 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

![yellow and brown leaves on white ceramic tiles](images/photo-1607296393394-6e25d0fc15cc-a52149fb57.jpg)

*Photo by [Tolga Ulkan](https://unsplash.com/fr/@tolga__) on [Unsplash](https://unsplash.com)*

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.

### Strategy 64

> “If you can't describe what you are doing as a process, you don't know what you're doing.”
>
> W. Edwards Deming, father of “quality” management.

My first internship was with GE Medical Systems. The management team at the time (Jeffrey Immelt & Keith Sherin) was subsequently hand chosen to succeed Jack Welch for a reason that was well known throughout the GE biosphere: Six Sigma.

Six Sigma is a quality management program that had been used by GE Medical Systems to not only ‘get everyone on the same page’ in terms of language, but systematically measure, across business lines and segments, process improvements that achieved a ridiculous level of increased profitability. Immelt and Sherin stepped in as CEO and CFO of GE Corporate and Six Sigma spread like a new religion across the company.

This way of thinking was driven by the idea that defects are ‘bad’, and that the best way to improve the product was to reduce the number of defects. It is a deceptively simple philosophy and was a completely different way of thinking about ‘fixing the problem’. Instead of focusing on individual employee contribution to the process, Six Sigma focused on the process itself. The famous red bean experiment is often used to explain how focusing on process improvement is a better investment in time and money than improvements made by individual employee performance. It suggests that individual performance does not matter if the process itself is flawed.

[▶ YouTube video (ckBfbvOXDvU)](https://www.youtube.com/watch?v=ckBfbvOXDvU)

Likewise, what can we do to improve the overall process of finding the holy grail of automated trading strategies?

We already have one great example of this—the shift from range to minute based charts, which greatly improved backtest accuracy. It doesn’t matter if you find the holy grail of automated trade strategy if the backtest is inaccurate. Since the backtest is our primary tool for identifying strategies for the forward test, it became imperative to **stop everything** until we could develop a better process, which entailed switching to a data series that was easier for the simulation to simulate.

What’s the next breakthrough? We’re going to work backwards to find that answer.

### Re-framing The Question

Moving from range to minute based charts was by far the best ‘change in process’ we’ve made so far. It increased the value of all strategies by making all backtests more reliable. While searching for the next best strategy is important, we’re also looking for that next best change in the strategy development process.

Working backwards, we want to end with a way to readily identify and eliminate trade defects. This requires a keen definition for what a defect is. If the result of the process is a portfolio with a 100% win rate, then **a defect is any trade that results in a loss.**

Over the next quarter, in addition to expanding our forward test to include additional asset classes, we’re also going to focus on placing the same process we’ve used to create Strategy 63 (and now Strategy 64) on our other strategies. By isolating a set of constraints we can focus on creating a large list of strategy variations with one thing in common: a 100% win rate. Then we can focus on the defect (trade loss) or when the trade loss occurred (which should be rare) rather than structural changes in the strategy (or its parameters) that increase profit factor. We can also focus on strategies with a low MAE, and low intraday drawdown; the lower the MAE, the lower we can set the stop loss.

This is a large project that we’ll be working on over the next two quarters. I know the approach is rather surgical, but I believe it will expose some large opportunities to apply across all strategies.

### Strategy 64 Description, Command Structure & Download (C#)

<!-- paywall-break: everything below was behind the subscriber paywall -->

The biggest issue with Strategy 63 is the large stop loss. It is built to rarely have a loss, but when it does, the loss is large. In other words, ‘defects’ have a large effect on net income. What we want is a strategy with:

1. a 100% win rate and 0 defects OR
2. a strategy with a 100% win rate and defects that have a small impact on net income.

Strategy 63 was the first portfolio to have a backtested win rate of 100% on over 1000 trades. Strategy 64 uses the same process we used to create Strategy 63, but uses micros to lower the impact of the drawdown.

These are the results of the Strategy 64 portfolio which has 3 different variations:

![](images/e4c0d13e-08a3-43aa-aa61-4937fb81c1ca_431x362.png)

Yes, net income is low, but it allows for growth through scale.

This portfolio has a backtested win rate of 100% on 1,266 trades over a one year period from March 1, 2022 to March 1, 2023. It made $15K and used 6 different micro futures contracts. Only one contract was used on each instrument.

With that said, let’s get into how to recreate Strategy 64 for yourself.

Strategy 63 used both [Strategy 44](../2022-03-01-automated-trading-strategies-44/index.md) and [53](../2022-09-01-automated-trading-strategy-53/index.md) at different periods of time to optimize entry. Strategy 64 only uses Strategy 44.

I won’t go into how to recreate strategy 44 because you can reference the description for the strategy in the strategy description, but I will tell you the time period or ‘pocket of time’ for each strategy variation.

The pockets of time are found by running an optimization on Strategy 44 and looking for the best periods of time to isolate.

These are the constraints I found to be the best across instruments:

![](images/cfca10b0-d550-4282-913d-f1120f5746db_516x96.png)

This shows that Strategy 64b is the most profitable across strategy variations.

And these are the parameters required for each strategy variation:

![](images/975cb34e-16d4-40e4-9e22-accfabed3d1b_1428x621.png)

All strategy variations are available for download below.

The hunt continues…

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 64 a-c for NinjaTrader 8 (C#):**

## **Click [Here](../../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/Strategy%2064a.zip "source: https://drive.google.com/file/d/1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/view?usp=share_link") for Strategy 64a (G-Drive)**

## **Click [Here](../../../downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/Strategy%2064b.zip "source: https://drive.google.com/file/d/1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/view?usp=share_link") for Strategy 64b (G-Drive)**

## **Click [Here](../../../downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/Strategy%2064c.zip "source: https://drive.google.com/file/d/14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/view?usp=share_link") for Strategy 64c (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm). You can also download the platform and use for free (unless trading live) by going to their website: https://ninjatrader.com/.

---

---

💬 [3 comments](comments.md)
