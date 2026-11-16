---
title: 'Automated Trading Strategy #93: Set Your Trading Strategies On FIRE'
subtitle: Strategy 3 made $115K over the last two months on one NQ contract; Strategy 93 is its bad ass successor.
date: '2025-04-20'
updated: '2025-04-20'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-93-set
slug: automated-trading-strategy-93-set
post_id: 161565639
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- futures trading
- Automated Trading Strategies
- Forward test
strategies:
- '93'
wordcount: 1859
comments: 0
reactions: 9
description: Strategy 3 made $115K over the last two months on one NQ contract; Strategy 93 is its bad ass successor.
cover_image: images/37ec1ed7-2dcb-4de4-aab0-af65c7e7b8d2_320x214.gif
downloads:
- file: downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/Q2 2025 Incubator.xlsx
  source: https://docs.google.com/spreadsheets/d/16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/edit?gid=656146786#gid=656146786
- file: downloads/gdrive/strategy93__1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/Strategy93.cs
  source: https://drive.google.com/file/d/1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/view?usp=sharing
- file: downloads/gdrive/strategy-93__19M8pZqkT3EpsuHKbfrWfcdUOns9Fru23/Strategy 93.txt
  source: https://drive.google.com/file/d/19M8pZqkT3EpsuHKbfrWfcdUOns9Fru23/view?usp=sharing
---

# Automated Trading Strategy #93: Set Your Trading Strategies On FIRE

*Strategy 3 made $115K over the last two months on one NQ contract; Strategy 93 is its bad ass successor.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-93-set) · 2025-04-20 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

We’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

---

The most important tool in our arsenal is the forward test. I’m currently running three forward tests and I’m in the process of building two more. A forward test is not a backtest; it uses live data on simulated accounts.

A few days ago I provided an update to the [Q2 Forward Test](../../the-mudder-report/2025-04-15-q2-2025-forward-test-results-week/index.md). Today I want to update you on The Incubator. Only the best strategies in The Incubator will make it to the Q3 Forward Test.

**[How To Set Up A Forward Test](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md)**

The Incubator is currently running a grand total of 66 strategy variations on a continuous basis. Here’s an overview of performance so far by instrument.

![](images/5772f6e6-a811-4982-85bb-d9494d09c708_947x573.png)

*Scroll to the bottom of this post for a list of all the strategies in the Incubator Portfolio*

The highest performing strategy is [Strategy 3](../2021-01-14-automated-trading-strategy-3/index.md). These are the performance results for Strategy 3 over the last two months:

![](images/ae65a3f6-f25c-4163-bffc-c00e5f924506_884x140.png)

The strategy was started on 2/19 and has been running in the Incubator ever since. It has made 193 trades and has a net profit of $115K.

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

These are excellent results, so I created another version of Strategy 3 to take advantage of this edge. This new strategy increased position size on higher probability trades based on performance and is listed as Strategy93Scenario1 in the Q2 Forward Test. It is currently up $236,965 on 44 trades after only three weeks, but it could have just as easily ended down $236,965. This is because the strategy is ***highly volatile***. There’s a defined edge, but it needs refining.

The strategy I’m going to share with you today is the latest version of Strategy 3. It has gone through a rigorous process to not only amplify profits based on highest probability trades, but trim losses on lowest probability trades. The result is a final Strategy 93, that is more profitable and less volatile. It available for download and described in detail below.

Before I share Strategy 93 with you, let’s talk about the process which can be applied to any strategy.

![](images/67557766-2b9f-4fa4-a331-a6c744261e61_320x214.gif)

Since the dawn of human civilization, fire has been our greatest tool—transforming darkness into visibility, cold into warmth, and danger into safety. In the trading world, the market can often feel like a dark and perilous forest, filled with uncertainty and hidden threats. Just as early humans relied on fire for survival and advancement, traders need a transformative methodology. Enter FIRE: **F**ilter, **I**solate, **R**efine and **E**xpand.

The FIRE Method isn't simply a standalone success story about Strategy 3—it's a process improvement strategy (think Six Sigma and LEAN for trading strategies) that’s been tested across the entire Incubator Portfolio. The results were conclusive:

- Remarkable average return improvements—approximately **895%**, with some strategies reaching as high as **6584%** improvement.
- Significant enhancements achieved by nearly half (**48%**) of all tested strategies, clearly demonstrating broad applicability.
- Strategies with extensive forward-tested trade histories consistently benefited most, underscoring the importance of substantial **forward test** trade data.

This chart clearly shows the dramatic improvements achieved by top-performing strategies in The Incubator:

- **SimStrategy42_NQ_55min_default** leads with an astonishing **6584% improvement**.
- Seven strategies achieved over **400% improvement**.
- All fifteen top strategies showed more than **100% improvement**.

![](images/7483211f-ab03-4d99-81d7-a47b3d2b1a46_2779x1580.png)

The following chart compares the win rates before and after applying the FIRE process for the top 10 strategies.

![](images/88fd9263-1bc0-47df-bc2f-33c4e3637dec_2767x1580.png)

Key observations:

- **Almost all strategies** showed significant win rate improvements.
- **SimStrategy7_GC_88min** had the highest final win rate at **100%** (up from **75%**).
- **SimStrategy1_141450100000FFTFFFF_75min** saw its win rate nearly double from **44.44% to 80%**.
- Even strategies with modest win rate increases often showed substantial return improvements.

The main takeaway here is that FIRE is an improvement process designed to distill and boost profits for any strategy. It’s not just about ‘Expanding’ or sizing up, like I did with the first version of Strategy 93. Yes, it made over $200K in a few weeks, but it was also highly erratic. This FIRE process is designed to help your strategies grow and preserve capital without the commensurate risk. It allows us to take advantage of volatile markets without having volatile cash flows.

Each step in this improvement ensemble provides another layer of improvement and support. Here’s an overview of the impact of each step on Strategy 3.

![](images/c3ecd1aa-5399-4da0-b159-43861c240fbe_864x612.png)

As you can see, the strategy starts off at $115K and a 1.84 profit factor, and ends with a combined $141K in net profit and a 4.09 profit factor. The Baseline is Strategy 3; the Combined FIRE is the new and improved Strategy 3 aka Strategy 93.

Here’s the impact of each step on net profit and profit factor:

![](images/8072764c-3c42-4739-87fd-d10b49feba3d_1224x696.png)

Notice how the Expand step has the most impact on overall net profit, but the Isolation step has the most impact on profit factor.

**Now the obvious question is: why not just go with Isolate or Expand over Combined, which has a lower profit factor and net profit, respectively.**

In a nutshell: I believe the Combined approach is more robust because it incorporates all methods. By robust, I mean consistent, smooth, reliable, lower drawdowns, etc.—it's the difference between a Hearts and Arrows Super Ideal and an Off Make.

Let’s take a look at the equity curve created after applying each step of the FIRE process to Strategy 3. The black dotted line is the Combined process.

![](images/d4a66373-4402-480d-982e-6a75061185bc_3176x1979.png)

While making fewer trades, the Combined approach is smoother and more consistent because it systematically reduces MAE and drawdown. These charts illustrate the impact of each step on drawdown and MAE.

![](images/69c42103-8e1d-4f0c-bff5-f22635f97576_2252x1984.png)

Each FIRE stage has a complementary contribution to the risk-reward equation:

- "Isolate" is strongest in risk-reward optimization
- "Refine" excels at reducing MAE and drawdown duration
- "Expand" is most effective at reducing maximum drawdown
- Trade-offs exist between different objectives. Different stages of the FIRE strategy optimize for different aspects of trading performance, but the "Combined FIRE" approach provides balanced benefits across the board.

Now I’ll explain what the FIRE process is and we’ll use Strategy 3’s transformation into Strategy 93 as a working example.

### The FIRE Method—Full Process: Strategy 93

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategy 3 is a very simple strategy. It uses a Polarized Fractal Efficiency (PFE) indicator for entry signals, determining whether to go long or short. The PFE indicator is a measure of price efficiency that ranges from -100 to +100 and helps identify trends. When PFE is rising, it suggests the market is becoming more trend-efficient (bullish), and when it's falling, it suggests the market is becoming less efficient (bearish).

The core logic of the strategy is straightforward:

- When the PFE indicator is rising, it enters a long position
- When the PFE indicator is not rising (falling), it enters a short position

The FIRE process applied the following steps:

#### *Filter Step—TIME FILTER:*

1. Used forward-tested data to create hourly and daily performance charts.
2. Identified specific time periods and days (e.g., 1 PM to 3 PM daily, Thursdays) where the strategy consistently underperformed.
3. Implemented a filtering logic explicitly excluding these identified low-probability periods.
4. The strategy excludes specific time periods that historically underperform— specifically hours 13-14 (1-3 PM) and all day Thursday. This eliminates predictably poor trading windows.

#### *Isolate Step—HARD STOP:*

1. Calculated as the 70th percentile MAE from the dataset (using Excel or Python). This becomes the hard stop.
2. Adjusted the strategy's stop-loss rules, setting the hard stop at this calculated MAE threshold.
3. The strategy implements a stop loss at $2,392, which represents the 70th percentile of Maximum Adverse Excursion (MAE) from forward-tested trades. This creates a consistent risk boundary.

#### *Refine Step—SKIP LOWEST PROBABILITY TRADES:*

1. Tracked losing streaks from the exported trade data and identified the optimal threshold (e.g., three consecutive losses) for pausing subsequent trades.
2. Implemented conditional logic in the strategy code to skip the trade immediately following a predefined consecutive loss count.
3. After 3 consecutive losses, the strategy automatically skips the next potential trade. This pattern recognition helps avoid trading during unfavorable market conditions.

#### *Expand Step—ADD SIZE TO HIGHEST PROBABILITY TRADES:*

1. This is the opposite of the Refine Step, but builds from the same data. I evaluated recent trade sequences to pinpoint *optimal* conditions for position size increases (such as two or three consecutive winning trades).
2. Introduced logic that dynamically adjusts position sizing according to this rule—tripling positions after two consecutive wins, and doubling after three consecutive wins, resetting after a loss.
3. The strategy implements dynamic position sizing based on recent performance —tripling position size after two consecutive wins and doubling after three consecutive wins. This capitalizes on periods of favorable performance.

The original core components are highlighted in gray. The FIRE Method is highlighted by color:

![](images/1a2fefbd-f1de-4462-a7a0-caadf0ff12ba_1555x1410.png)

I know some of you are going to try this methodology using backtest results, but it won’t work, at least not for Strategy 3 using NT8. The results of Strategy 3’s backtest and Forward Test are very different, even at higher time frames. It is imperative to use actual forward test data or you will find yourself in a very special kind of trader quicksand that I like to call “the twilight”.

Next Steps:

- Re-calibrate each step based on the most recent forward-tested data, ensuring sustained effectiveness. Ultimately, I’d like to build agency into the system so that it re-calibrates continuously.
- Add additional instruments to Strategy 3 in the Incubator. Since Strategy 93 is customized for NQ, we will need to use Strategy 3 as the generic strategy to collect data on before applying the FIRE process.
- Create a FIRE-based portfolio.

I look forward to sharing the results of this portfolio with you in a few months!

What else is in the pipeline:

- Sector Analysis With ML
- Mean reversion using Z-scores
- Agentic workflows/frameworks for traders
- Funded trader evaluation strategies
- Time series optimization

As always, if you have any questions/comments/suggestions, please send me an email or leave a comment below.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Click [here](../../../downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/Q2%202025%20Incubator.xlsx "source: https://docs.google.com/spreadsheets/d/16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/edit?gid=656146786#gid=656146786") for the Incubator Portfolio

### Click [here](../../../downloads/gdrive/strategy93__1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/Strategy93.cs "source: https://drive.google.com/file/d/1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/view?usp=sharing") to download Strategy 93 for NT8 (cs)

### Click [here](../../../downloads/gdrive/strategy-93__19M8pZqkT3EpsuHKbfrWfcdUOns9Fru23/Strategy%2093.txt "source: https://drive.google.com/file/d/19M8pZqkT3EpsuHKbfrWfcdUOns9Fru23/view?usp=sharing") to download txt file

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
