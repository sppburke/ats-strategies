---
title: Q2 2025 Forward Test Results (Week 7)
subtitle: The Mudder Report
date: '2025-05-14'
updated: '2025-05-18'
url: https://automatedtradingstrategies.substack.com/p/q2-2025-forward-test-results
slug: q2-2025-forward-test-results
post_id: 163482872
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- futures trading
- Automated Trading Strategies
- Live Test
- Forward test
wordcount: 1750
comments: 3
reactions: 1
description: The Mudder Report
cover_image: images/eabf9fb0-8975-4ff0-ae65-c9a5f2ff8e86_320x480.gif
downloads:
- file: downloads/gdrive/strategy94v2__1zv0qusDoQlF3eVx243m7YuHJMTrEbBUH/Strategy94v2.zip
  source: https://drive.google.com/file/d/1zv0qusDoQlF3eVx243m7YuHJMTrEbBUH/view?usp=sharing
- file: downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/Q2 2025 Forward Test Portfolio _ Week 7.xlsx
  source: https://docs.google.com/spreadsheets/d/1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/edit?usp=sharing
---

# Q2 2025 Forward Test Results (Week 7)

*The Mudder Report*

> [Original post](https://automatedtradingstrategies.substack.com/p/q2-2025-forward-test-results) · 2025-05-14 · The Mudder Report · paid subscribers

***IMPORTANT:** Past performance is no guarantee of future results. All backtests and forward tests represent hypothetical or simulated trading—not actual profits or losses. Trading futures carries extreme risk; only use capital you can afford to lose. Any success shown here is atypical. **Be prepared for the possibility of losing your entire account.** This content is strictly educational.*

---

We're not just developing strategies—we're on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) first, then feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

***Not all strategies are included with the subscription. Click the button below for a list of all strategies included with the subscription.**

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

![](images/1720c761-23bb-4870-a871-a81a4887d965_360x150.gif)

*From Al Pacino’s [best speech](https://www.youtube.com/watch?v=f1yWSePMqsk) in the movie Any Given Sunday*

**The evolution of the Forward Test:**

- **2023:** After years of failed live tests based solely on backtests and walk-forward analysis, I finally started [forward testing](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md). It was a game changer. Backtests can give you a general indicator of edge, but they often fail, especially for intraday strategies. *Click [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?discrepancies_real-time_vs_bac.htm) for a list of reasons why backtests often differ from actuals—and this just talks about the engine, not the data.* Your best bet is to run as many strategies in a forward test as you can. Use the data stream you will use when trading live. Automate the entire process and then identify/analyze the winners and losers. That’s what I’m doing here.
- **2024:** Methodology upgrade—began tracking individual variations instead of strategy groups. Allowed for greater granularity and deeper insights.
- **2025:** Alpha hunting through ML pattern recognition, optimal portfolio allocation, and advanced risk management. Strategy 94 was the first application of this, and I’ll provide an update on how Strategy 94 is performing in a moment.

**What is the Q2 Portfolio Composition?**

- **Scale:** 11 distinct strategies with 37 variations
- **Timeline:** Launched March 23, 2025, 6 PM EST. Will run through mid-June.
- **Legacy performers:** Three strategies carried over from Q1 (4c, 44b, 77c).
- **New blood:** Eight strategies advanced based on stellar Q2 Incubator performance.
- **Instrument Diversity:**

  - NQ (Nasdaq futures): 22 strategies
  - ES (S&P 500 futures): 7 strategies
  - MNQ (Micro Nasdaq futures): 2 strategies
  - GC (Gold futures): 2 strategies
  - Specialized instruments: ZB (Treasury bonds), RTY (Russell 2000), CL (Crude oil), 6B (British Pound), YM (Dow Jones), and HG (Copper)

**Timeframe Range:** Multiple timeframes from 3 to 90 minutes

So how is the portfolio doing?

Key Insights:

- **Portfolio is green**: full log shows **+$30.4K** net on 1,199 contracts, but the win is fragile.
- **Eighty-five percent of profit comes from 9 small-lot strategies** (each >$1K, none ever >3 contracts). They account for just **35% of total risk**.
- **Time risk**: the worst draw (-$52K) happened trading ES around 10:30 a.m. ET; best burst (+$236K) was NQ shorts held past the 4 p.m. cash close.
- **Edge window**: heat-map confirms **Mon–Wed 4:00-09:00 ET** and **Thur afternoon fade** are positive; Fridays show mild bleed.
- **Hedging isn’t a buzzword.** The ZB play proved its worth exactly when ES blew up.

#### Top five strategies this quarter:

#### 1. SimAccount77 — *“Deep-Swing”*

**Stat line:** 12 contracts, **+$86,060**, **Profit Factor ∞** (zero losers), Max MAE $6,905

Think of this one as the swing-trader who shows up twice a week, nails the direction, and leaves before the crowd realizes what happened. The logic is built around a 74-minute bar series—an oddball timeframe that filters out micro-noise, but still catches asymmetrical overnight moves. Twelve entries, twelve exits, all green—hence the “infinity” profit factor. ***Note: This strategy is currently unavailable with the subscription. Please contact me directly if you would like to purchase.***

---

#### 2. SimAccount93 — *“The Siege Engine”*

**Stat line:** 44 contracts, **+$236,965**, Profit Factor 4.5, Max MAE $47,970

This is the high-conviction discretionary overlay that drops two- and three-lot mini-swings when Nasdaq sentiment turns. The monster win occurred on April 4 from a cascading short that captured a 900-point intraday flush. The real talent here is **discipline on re-entry**: after every scale-out the system demands a fresh 30-minute lower-high before adding size. That rule alone cut what would have been a $140K drawdown in half. I had to disable this strategy due to high volatility, but will be adding its tweaked [cousin](https://automatedtradingstrategies.substack.com/publish/posts/detail/161565639) to the Incubator in Q3.

---

#### 3. SimAccount43 — *“Mean-Reverting Baby”*

**Stat line:** 2 contracts, **+$4,620**, **Profit Factor 13.2**, Max MAE $745

A boutique filter—this is the *“catch-the-knife safely”* play: microscopic trade count, laser-tight stops, and a one-contract scale-out. In back-tests it fires six times a month; in real trading I’ve seen exactly two fills. This strategy is available for download [here](../../strategy-descriptions/2022-02-15-automated-trading-strategy-43-and/index.md).

---

#### 4. SimStrategy49 — *“Risk-Off Hedge”*

**Stat line:** 42 contracts, **+$6,281**, Profit Factor 3.2, Max MAE $3,938

Whenever ES volatility spikes, this bond-futures strategy quietly goes long three or four ZB contracts. It exits in thirds. The kicker: during the ES 52-min disaster on May 2, ZB booked +$1,406, shaving 7% off the day’s portfolio draw. This strategy is available for download [here](../../strategy-descriptions/2022-06-16-automated-trading-strategy-49/index.md).

---

#### 5. SimAccount94 — *“Nano-Scalper Deluxe”*

**Stat line:** 83 contracts, **+$8,305**, Profit Factor 2.1, Max MAE $3,060

This is your **high-frequency crowd-pleaser** —ninety-second average hold, 100% win-rate. It lives for the first wave of US cash hours (09:30-11:30 ET). The edge isn’t massive per trade (about $100 gross) but at 40–50 micro-fills a week the wins snowball without scaring the risk committee. The problem with crowd-pleasers is that they tend to be undercover alchoholics—every now and then they crash. When this happens, the impact on the portfolio is brutal. While this variation performed well, other variations did not. The good news is that I’ve been testing several variations of this strategy and one variation is the clear winner. I’ll share that analysis with you in a moment. *Strategy 94 is available for download at the bottom of this post.*

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

With that, I want to share with you the full forward test. Again, this is not a backtest. This is a forward test using simulated accounts on live data.

The first column is the Strategy, followed by the number of trades, the approximate strategy start date, the date of the last trade, net profit and finally maximum MAE (intra-trade drawdown). Note, the first and last strategies have been disabled since April 4 due to extreme volatility as evidenced by the Max MAEs for both strategies:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/5accaebe-8948-4e6f-9d0f-5ab88234a11c_1577x882.png)

In total, we have 1199 trades on a net profit that is flat to positive.

- Strategy 77c continues to perform. This is still one of my favorite strategies.
- Strategy 3 is performing well. With 129 trades, the strategy clearly has an edge and is now up $10K.
- Strategy 49 traded on ZB, and made $6K in ~1 month.
- My biggest disappointment is Strategy 83c, which has almost completely derailed after a great performance in Q4 of 2024 and Q1 of 2025. The belle of the ball has lost her bloom, at least for now.
- Both versions of Strategy 47 will be disabled due to poor performance.
- All versions of Strategy 94 except the 62-minute data series will be disabled.

#### Let’s talk about Strategy 94…

Strategy 94 is actually a derivative of Strategy 44. Strategy 44:

- Crushed expectations in Q3 and Q4 of 2024.
- Continued domination through Q1 2025.
- Had extraordinary stats: only 2 losing trades out of 79 total trades (both losses occurred at midnight on 2/21 (pattern identified and addressed)).
- Average trade duration is 7 min allowing for increased capital allocation.

After deep analysis of time-of-day patterns and sequential trade behaviors, Strategy 94 emerged as the enhanced version of its predecessor—skipping the Incubator phase to debut directly in the Q2 Forward Test. So while Strategy 44b is no longer available through the subscription, you can download its successor below (94v2).

Strategy 94 has been tested for approximately 2 months now and there **are** some issues, especially with the lower duration time series. While Strategy 94 accounts for some of these strategy variations based on profit factor, it also accounts for some of the biggest hits by net profit. As a bundle, it drags the book down ~$115K on 376 trades. Its 62-minute flavor is the lone bright spot; running *only* that slice would have lifted portfolio P&L by **~$90K to $121K** and cut contract count by two-thirds. Here’s an overview of those scenarios:

![](images/c7e22db8-d301-4d41-833e-2177899c998c_1247x298.png)

So the best data series to run all four scenarios on is 62 minutes. Not only does it have a 100% win rate, but the Max MAE (intratrade drawdown) is less than $250. That’s great for this kind of strategy—it means we can drastically reduce the stop loss.

Since this is a scalping strategy, I also wanted to see what impact setting the bars to calculate on each tick (**OnEachTick**) rather than on each close of bar (**OnBarClose**) would have. **OnBarClose** means the bar is calculated once at the close of the bar. **OnEachTick** means the bar is calculated on every single tick. **OnPriceChange** means once for each price change. For NT8 you can change this in the strategy settings:

![](images/8c327bb4-4796-44ec-a656-ef33c859c0ce_2342x1700.png)

#### So what happened?

The table below provides the results. Each strategy variation for Strategy 94 is compared on the left. The **Calculate On Close** results are first; the **Calculate On Tick** results are next. The 62-minute version is highlighted in yellow for both.

In addition to having ~7x more trades (in half the time), the **Calculate on Tick** versions also produced a higher net profit and Max MAE. All had 100% win rate except for Scenario2, which still had positive equity. This also shows that the stop loss can be adjusted to $300 for **Calculate on Close** and $6K for **Calculate on Tick**.

![](images/de6c22e4-0200-47c0-a5fe-68d4bdfc4983_1534x401.png)

*Follow the yellow brink road…We’ll see if the 62 min series hold up for the rest of the quarter.*

So I’ll be cutting back to the 62-min variations going forward. I’ll also be adding 62-min variations that **Calculate on Tick**.

***NOTE:** In NT8, the backtest only calculates on bar close. From my understanding, the only way to test **Calculate on Tick** scenarios is market replay and live.*

#### What’s Next:

Look for evaluation strategies on the horizon as well as a podcast about the use of transformers in agentic frameworks. There’s also another scalping strategy I’ve been analyzing in the Incubator and it’s getting some great results: [Strategy 82.](../../strategy-descriptions/2024-05-02-automated-trading-strategy-82-gods/index.md) I will probably add it the Q3 Forward Test.

Need clarification? Email me directly or leave a comment below.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Click [here](../../../downloads/gdrive/strategy94v2__1zv0qusDoQlF3eVx243m7YuHJMTrEbBUH/Strategy94v2.zip "source: https://drive.google.com/file/d/1zv0qusDoQlF3eVx243m7YuHJMTrEbBUH/view?usp=sharing") for Strategy 94v2

### Click [here](../../../downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/Q2%202025%20Forward%20Test%20Portfolio%20_%20Week%207.xlsx "source: https://docs.google.com/spreadsheets/d/1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/edit?usp=sharing") for the Q2 Portfolio

---

💬 [3 comments](comments.md)
