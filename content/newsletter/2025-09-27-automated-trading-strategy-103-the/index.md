---
title: 'Automated Trading Strategy 103: The Dog'
subtitle: 'This strategy made $3K in one week using micros. '
date: '2025-09-27'
updated: '2025-09-28'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-103-the
slug: automated-trading-strategy-103-the
post_id: 173758007
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '103'
wordcount: 1730
comments: 0
reactions: 7
description: This strategy made $3K in one week using micros.
cover_image: images/63c6649c-0b8c-4906-877e-8c3f949ce611_480x270.gif
downloads:
- file: downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/Strategy103_The Dog.zip
  source: https://drive.google.com/file/d/1gTETxvEf707V6V4zBS-Fq6Uelid8exui/view?usp=sharing
---

# Automated Trading Strategy 103: The Dog

*This strategy made $3K in one week using micros.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-103-the) · 2025-09-27 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

We're not just developing strategies—we're on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

I like automated trading for many reasons. The primary reason: it takes the emotion out of trading. Over the years, however, I’ve realized that many of you are interested in automated trading because you don’t know how to trade manually and automated trading serves as a learning tool.

Strategy 103 is a strategy that is specifically designed for those using automation to learn manual trading concepts. It’s simple in concept, yet surprisingly challenging to automate properly (trust me, I learned this the hard way through multiple database crashes).

This is also the first strategy I teach people for manual trading because it fundamentally shifts how you think about markets. The goal is to take your mind off price prediction and redirect it to order placement—a subtle but game-changing adjustment in perspective.

In many ways, this strategy reminds me of something my tennis instructor would always say—”keep your eye on the ball”. It seems counter-intuitive in the moment, but you have to watch the ball before you can think about placement. If the ball is price, then your goal as a trader isn’t to predict where it’s going—it’s to position your orders optimally to capitalize on its inherently stochastic movement.

That’s exactly what this strategy teaches you: where to focus and how to think about order placement rather than price prediction.

#### The Challenge: When Good Strategies Break Bad

Any strategy that trades like a professional human trader needs to act quickly and update orders constantly. This is precisely where most automated strategies fail—and where I ran into serious problems developing The Dog.

I experienced database crash after database crash. The strategy would work beautifully in testing, then blow up when running at full speed. The culprit? Something called “throttle”—the safety mechanisms that platforms use to prevent runaway algorithms from flooding the system with orders.

In NinjaTrader, if a strategy submits too many order modifications in a short burst, the platform automatically disables it. You’ve probably seen this yourself—your strategy suddenly “turns itself off” for no apparent reason.

After weeks of frustration, I discovered a solution that’s actually a form of risk management I’d never considered before—and it’s now built into The Dog strategy.

Here are the results of running Strategy 103 for one week on a set of micros:

![](images/9483962b-199d-4f64-8c2e-f8cef784df39_688x834.png)

My one way commission is $.09 on micros so total commission is $93.78.

Using standard contracts, we’re looking at $37K for the week with $615 in commissions ($.59 per side).

Here’s an example of how The Dog moves. This is a high-frequency strategy that executes 50-100 trades per day depending on bar frequency. The 7 min video below shows how the strategy works at 50x speed, demonstrating the strategy applied to MGC and MHG (though it works on almost any instrument).

<!-- paywall-break: everything below was behind the subscriber paywall -->

**🎬 Video:** [ATS Strategy 103_The Dog.mp4 (7:32)](media/ats-strategy-103-the-dog.mp4)

The Dog was trained on 1 minute data, but you can use 5 minute or higher as I’m doing here.

#### So What Makes This Strategy Special?

Three things set The Dog apart from typical strategies:

1. **It’s based on the same statistical principles Renaissance Technologies used** to build the most successful quant fund in history
2. **It includes custom throttle protection** that took months to perfect—preventing the database crashes that plague most high-frequency strategies
3. **It uses intelligent position scaling** that maximizes profit potential while managing risk in a way manual traders can actually understand and replicate

Ready to see exactly how it works?

#### The Secret Sauce

We’ve talked a lot about Renaissance Technologies in the past, and for good reason—it’s widely considered the most successful quantitative investment firm in the world. Founded in 1982 by Cold War codebreaker and mathematician Jim Simons, RenTech has generated average annual returns of 66% *before fees* for over 30 years. To read more about Jim Simons and his methods, click [here](../../ats-research/2025-08-06-from-codebreaking-to-market-mastery/index.md).

The core of Renaissance’s strategy, as revealed in Gregory Zuckerman’s *The Man Who Solved the Market*, is the identification of non-random patterns in market data. This fundamentally involves identifying when an asset’s price has deviated from its historical average, with the expectation that it will eventually revert.

One of Renaissance’s earliest and most foundational strategies was statistical arbitrage—a sophisticated application of the mean reversion principle.

#### Core Trading Logic

Strategy 103 employs a contrarian mean reversion approach:

- **Buy Low:** When price falls below the middle Bollinger Band (20-period SMA), the strategy places buy limit orders at the lower Bollinger Band
- **Sell High:** When price rises above the middle Bollinger Band, it places sell limit orders at the upper Bollinger Band

The strategy can scale into positions with up to 3 entry levels:

- Level 1: Entry at the Bollinger Band (lower for longs, upper for shorts)
- Level 2: Additional entry further beyond the band by 0.5 standard deviations
- Level 3: Final entry at 2x the scale step (1 standard deviation beyond the band)

Each subsequent level uses a multiplied position size (default 2x multiplier), allowing for aggressive averaging down/up when the market moves against the initial position.

All positions exit at the middle Bollinger Band (the 20-period moving average). This represents the “mean” that prices are expected to revert to. The period will change based on the volatility of the session and instrument. You’ll need to play around with this a bit to get it right.

Stops use ATR (Average True Range) with a default of 1.5x ATR from the average entry price.

So this is a classic mean reversion strategy that assumes:

- Price tends to oscillate around a moving average (the mean)
- Extreme deviations from the mean (beyond Bollinger Bands) present trading opportunities
- Price will eventually revert back toward the average

The scaling-in feature allows you to improve your average entry price when the market temporarily moves against you, potentially increasing profits when the reversion occurs.

Of course the biggest risk consideration is a fast-moving, trending market. In other words, this strategy works best in ranging or choppy markets where price oscillates regularly between support and resistance levels, making it ideal for markets that exhibit mean-reverting behavior, even if trending, rather than strong/fast directional trends.

As I said above, there are certain instruments that are better suited than others for mean reverting markets and I’ll be introducing a companion strategy for those instruments in the coming month.

In addition to strong, directional trends, you also need to be concerned about fast moving markets due to issues with order handling. As a warning, **this strategy may blow up your database if you run it in market replay at high speeds or live during highly volatile hours**, but there are a few things you can do to help prevent this and I’m going to walk you through them now. Still, **I highly recommend making a backup of your database before starting this strategy.**

#### Preventive Measures

Any strategy that uses aggressive order management and/or modifications is going to need to develop a way to prevent throttle, especially when combined with tick by tick execution and potentially an auxiliary tick series. All of which creates a high volume of order state changes that can stress NinjaTrader’s order database.

Another issue that comes up with this strategy is multiple concurrent entry orders. This strategy places up to 3 limit orders simultaneously (L1/L2/L3 or S1/S2/S3) with EntriesPerDirection = 10. While this allows for many pending orders at once, it also increases the complexity of order state management. The biggest concern here is a conflict in race conditions, where orders are being modified while fills are being processed.

The best way to approach this is with a custom throttle. For example, instead of attaching a separate stop and target to every scale-in order, the strategy uses a single stop and single target for the *entire* position. That translates into fewer live orders, fewer changes and less noise overall. The strategy also *adjusts* orders instead of canceling. So when stops or targets need updating, it just modifies the existing order instead of canceling and creating a new one. This cuts the order traffic in half—one message instead of two. Perhaps the most important preventative (and risk) measure is to **cancel all working stops and targets when flat**. Additionally, orders are only placed on the first tick of a new bar when flat. This keeps it from blasting out new entry orders every tick.

Bottom-line: the code avoids throttle because it keeps order traffic lean, only updates when necessary, modifies instead of recreates, and wipes the desk clean when flat. This is *broker-friendly* pacing.

I would also advise conservative parameter settings when you first get started:

![](images/a683c416-a827-4229-bbbd-3f593d239977_994x663.png)

You might want to try variations of this on different instruments, bar types and even channels like Keltner and Dochian. I’ve got one version testing now that confirms trend with ADX.

As always, if you have any questions/comments/suggestions, please send me an email or leave a comment below.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Click [here](../../../downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/Strategy103_The%20Dog.zip "source: https://drive.google.com/file/d/1gTETxvEf707V6V4zBS-Fq6Uelid8exui/view?usp=sharing") to download Strategy 103 The Dog:

**I highly recommend making a back up of your database before starting this strategy.**

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**
