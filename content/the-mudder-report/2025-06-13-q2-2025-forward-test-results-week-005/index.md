---
title: Q2 2025 Forward Test Results (Week 11)
subtitle: 'The Mudder Report: Trading smarter, not harder '
date: '2025-06-13'
updated: '2025-06-14'
url: https://automatedtradingstrategies.substack.com/p/q2-2025-forward-test-results-week-005
slug: q2-2025-forward-test-results-week-005
post_id: 165877548
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- futures trading
- Automated Trading Strategies
- Forward test
wordcount: 1256
comments: 2
reactions: 2
description: The Mudder Report
cover_image: images/83a1b2e3-a782-4129-b0c2-5c8c5644899e_320x214.gif
---

# Q2 2025 Forward Test Results (Week 11)

*The Mudder Report: Trading smarter, not harder*

> [Original post](https://automatedtradingstrategies.substack.com/p/q2-2025-forward-test-results-week-005) · 2025-06-13 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

We're not just developing strategies—we're on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) first, then feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

![](images/1720c761-23bb-4870-a871-a81a4887d965_360x150.gif)

*From Al Pacino’s [speech](https://www.youtube.com/watch?v=f1yWSePMqsk) in the movie Any Given Sunday*

**The evolution of the Forward Test:**

- **2023:** After years of failed live tests based solely on backtests and walk-forward analysis, I finally started [forward testing](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md). It was a game changer.
- **2024:** Methodology upgrade—began tracking individual variations instead of strategy groups. Allowed for greater granularity and deeper insights.
- **2025:** Alpha hunting through ML pattern recognition, optimal portfolio allocation, and advanced risk management techniques. I am also creating a model that uses RL to train data at the strategy/trade level for strategy selection. The reward is a good prediction. The reward is increased for a higher profit factor. Strategy selection is on a daily basis and the model learns from each new day.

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

So how is the portfolio doing over the last 11 weeks? We’ll look at:

- Top 5 performing Strategies
- Top 5 performing hours by profit factor for the portfolio (these are your best hours to enable strategies)
- Worst days and hours to enable strategies in the portfolio
- Sequential patterns and structural edges found with ML techniques along with three strategy ideas to take advantage of these patterns.

If you’re just looking for a chart with the performance results (profit factor, trade count, win rate, and net profit) of all strategies in the portfolio, please scroll to the bottom.

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### Q2 Forward Test 2025 Results:

We started off with a bang—tariff talk sent two strategies flying; one down $200K (83c), the other up $200K (93). Both were too risky to keep enabled so the last trade date was April 4.

After removing these accounts, the portfolio shows -$25K in losses. However, the analysis reveals a clear path to +$700K in annual profits through systematic improvements and I’m going to tell you exactly what those improvements are. First, here’s an overview of total performance.

![](images/7e583992-ca8a-4607-b617-7f96517ef51d_1095x402.png)

*Removed: SimAccount93Scenario1 (removed due to high risk), SimAccount83c_ES52min_14141 (outlier skewing analysis)*

**Key Insights:**

- Top 5 Performing Strategies (after exclusions)

  - **SimAccount77_NQ74min_31-113**: 15 trades, 60.0% win rate, **$85,918.00**
  - **SimAccount77_NQ70min_31-113**: 10 trades, 100% win rate, **$22,760.00**
  - **SimAccount77_NQ43min_31-113**: 8 trades, 50.0% win rate, **$9,375.00**
  - **SimAccount14_GC_88min**: 38 trades, 47.4% win rate, **$8,690.00**
  - **SimAccount94_Scenario1_18min**: 59 trades, 100% win rate, **$8,305.00**
- Top 5 Performing Hours by Profit Factor for the portfolio:

  ![](images/92ad700e-187e-40ad-8381-dcf915e5d7da_1824x482.png)

  *ET*

  - Takeaway: If you can only enable trades for two hours a day, make it the 10am to 12pm timeframe, 8 to 9 am also does well.
  - Strategies enabled during the 6pm to 8pm time period tend to perform better as well, with the highest net profit going to market open at 6pm.
  - There’s a strong opportunity for all trades entering in the 6pm hour. In total, there were **98 trades at market reopen with a profit factor of 3.2.**
- Here’s the top 5 worst performing hours by profit factor:

  ![](images/84d202af-559b-44b9-a2eb-591847bb1ed0_1818x466.png)

  *ET*

  If possible, you want to avoid enabling strategies during these hours.
- **I want to talk a bit about Strategy 94:**

  - Overall Strategy 94 Performance:

    - Total trades: 389
    - Net profit: -$108,525.00
    - Average win rate: 87.4%
    - Problem: High win rate but terrible profit factor (0.45)

What can we do with this information? We can make changes in Q3. There’s no guarantee that these strategies will perform the same next quarter, but if they do, these changes could have made a significant difference to Q2 performance. Here’s a chart showing the individual impact of making certain changes based on the observations above:

![](images/f2812cd9-e7dc-4c49-a723-f9386c65b7a7_1834x782.png)

With all improvements made, we go from -$25K to +$737K. The swing is a game changer.

#### Critical Insights

- **Profit Factor vs Win Rate:** Strategy 94 proves high win rate (87.4%) means nothing with poor risk/reward. Its 0.45 profit factor is destroying returns despite winning most trades.
- **Time is Everything:**

  - The difference between trading at 11 AM (profit factor: 5.82) versus 1 AM (profit factor: .08) is a 73x difference in profit factor. Do not take this lightly. If you knew that a job paid 73x more at 11 am than it did at 1 am, why would you every want to work at 1 am?
  - Worst days are predominantly Wednesdays: Fed minutes often released Wednesday afternoons

    - May 21 (Wed): -$54,617
    - March 26 (Wed): -$35,155
    - May 7 (Wed): -$31,480
  - Best risk/reward on Thursdays.
- **Quality Over Quantity:** The top 3 NQ strategies have only 33 total trades but generate $118,053. Focus on quality setups.
- **Sequential Patterns:** There is a slight recovery bounce after bad days. After a -20K day, the next day averages +$8K.
- **The 6 PM ET Edge**: Market reopen (6 PM ET) shows consistent profitability with profit factor of 3.20. This structural edge should be explored more. A few examples include:

  - "Globex Gap Fade": Works because gaps often fill in overnight session

    1. If futures gap > 0.5% from 4 PM close
    2. Fade the gap with tight stop
    3. Target: 50% gap fill
  - "Opening Range Breakout"

    1. Define range in first 30 min of Globex (6:00-6:30 PM)
    2. Enter on break with volume
    3. Stop: Opposite side of range
    4. Target: 2x range
  - "Momentum Continuation"

    1. If strong trend into 4 PM close, wait for 6 PM reopen
    2. Enter on first pullback
    3. Ride overnight momentum

#### Action Items For Q3

- BLOCK ALL TRADING during hours with profit factor < 0.5
- FOCUS TRADING during hours with profit factor > 3.0:
- DISABLE Strategy 94 during Monday & Tuesday (worst days)

  - Test Thursday-only trading (only profitable day)
  - OR simply disable all Strategy 94 variations (+$108,525 immediate improvement)
- Double Down on Winners

  - SimAccount77_NQ74min_31-113: Increase from 1 to 2 contracts
  - SimAccount77_NQ70min_31-113: Increase from 1 to 2 contracts (100% win rate!)
  - SimAccount14_GC_88min: Maintain current size but monitor closely
- Create hour-specific position sizing:

  - Profit factor > 4 = 2x size, Profit factor 2-4 = 1x size, Profit factor < 1 = no trade
- Implement maximum loss per hour limits based on historical data
- Create variations of high Profit Factor strategies for different instruments, bar frequencies

The path forward is crystal clear:

- Trade only during high profit factor hours
- Eliminate or severely restrict Strategy 94
- Double down on the proven NQ strategies
- Exploit the 6 PM ET market reopen opportunity

If you have any questions/comments/suggestions, please send them along…

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

![](images/8a650c02-c5d4-4cf4-b245-1a54c25cdf01_1372x1784.png)

---

💬 [2 comments](comments.md)
