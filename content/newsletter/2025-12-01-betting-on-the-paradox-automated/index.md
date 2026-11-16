---
title: 'Betting On The Paradox: Automated Trading Strategy 106 '
subtitle: solvency > infinity
date: '2025-12-01'
updated: '2025-12-01'
url: https://automatedtradingstrategies.substack.com/p/betting-on-the-paradox-automated
slug: betting-on-the-paradox-automated
post_id: 180330557
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '106'
wordcount: 2038
comments: 0
reactions: 8
description: solvency > infinity
cover_image: images/13c689e3-3b57-4b27-915f-ce35a9d0f14b_2752x1536.png
downloads:
- file: downloads/gdrive/strategy106__1oRxoowgdxT1F00aW5Kby4nL-uPZRpHo9/Strategy106.zip
  source: https://drive.google.com/file/d/1oRxoowgdxT1F00aW5Kby4nL-uPZRpHo9/view?usp=sharing
- file: downloads/gdrive/medianoptimization__1aYXFAKqxeELNejujjqUDe2BG4G6ddPzO/MedianOptimization.zip
  source: https://drive.google.com/file/d/1aYXFAKqxeELNejujjqUDe2BG4G6ddPzO/view?usp=sharing
---

# Betting On The Paradox: Automated Trading Strategy 106 

*solvency > infinity*

> [Original post](https://automatedtradingstrategies.substack.com/p/betting-on-the-paradox-automated) · 2025-12-01 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

> **“I**n all chaos there is a cosmos, in all disorder a secret order.**”**
>
> —Carl Jung

In 1738, a mathematician named Daniel Bernoulli (not to be confused with his father Johann, his uncle Jacob, or any of the other six Bernoullis who made math history a family affair) solved a paradox that had baffled probability theory for decades. He did so with a simple coin-flip game.

The rules were simple: The pot starts at $2. If the coin lands on tails, the pot doubles to $4. If it lands tails again, it doubles to $8. It keeps doubling until you flip heads, at which point you take the money and the game ends.

The math says the expected value of this game is infinite. Since the pot can theoretically double forever, the average payout is limitless.

So, here’s the question: **How much would you pay to play this game?**

Math theory says you ***should*** be willing to sell your house, cars, stocks to buy a ticket to this amazing game. In reality, nobody would pay more than $20.

This is what’s known as the **St. Petersburg Paradox (**Bernoulli solved it while working in St. Petersburg). His paper introduced the concept of **expected utility**—the idea that the *value* of money isn’t just the dollar amount, but how much that money is worth *to you* (which diminishes the more you have). He realized that while winning $100 million is 100x better than winning $1 million in theory, in practice:

- The first $1 million changes your life (High Utility).
- The next $99 million just changes your score (Low Utility).

Conversely, **losing everything** has infinite negative utility. If you bet your last $10,000 on a great trade and lose, you can’t pay your mortgage—the utility cost of that loss is far greater than the numerical dollar value.

The St. Petersburg Paradox teaches us that **solvency > infinity.**

The utility function is personal and often inverted for retail traders. We hold losers (risking ruin) and cut winners (capping utility). This is the opposite of the St. Petersburg solution.

So what is the solution?

Our job is not to optimize math (dollars); it’s to optimize emotion (utility). We need to bet WITH the Paradox, not against it.

For the last few weeks, I’ve been obsessing over the creation of a custom system to fix this problem. In other words, I’m looking to create a strategy with an insulated floor (a limited drawdown). I think this strategy would complement the Automated Portfolio Managers (APMs) I have planned for the The Live Test in January. When I say custom, I mean a barbell system created with strategies that have **already been forward-tested**.

For all of you that might be new to the hunt, backtests are highly inaccurate for myrida reasons. I use them to test mechanics and gain direction more than as a true determination of performance. This is why I’m currently **forward-testing** (running strategies on simulated accounts using live data) **over 200 strategy variations**. I used these strategies to find the two ***best*** strategies for this experiment—my best **shield** and my best **spear**. I then merged these two strategies into a barbell strategy.

This is the performance of Strategy 106 when the forward test for both strategies was combined (Jan 2025 – Nov 2025):

- **Net Profit: $199,020**
- **Profit Factor: 2.29**
- **Max Drawdown: -$26,105 (Recovered quickly by the income leg)**
- **Correlation Between Both Strategies: 0.01 (Mathematically Independent)**

I’m handing over the keys to 106 today. You can download the strategy code at the end of this post. I’ve also attached the custom optimization metric I used to refine it—a non-native tool that I believe is essential because it filters out the ‘lucky’ trades that win rate often hides.

#### What Is A Barbell Strategy?

![](images/5321c5fa-305b-48ea-bfd8-25cc3b4a3658_2816x1536.png)

A barbell strategy is a method of portfolio allocation where you invest in two extremes: high-risk, high-reward assets on one end and safe, low-risk assets on the other, while avoiding the middle ground. It balances safety with the potential for significant gains. Think of a physical barbell with weights on both ends and nothing in the middle. One end is your shield; the other your spear.

- **Shield Strategy:** High win-rate, small gains, tight stops (income/survival).
- **Spear Strategy:** Low win-rate, uncapped potential wins, loose/no stops (wealth creation).

This is a structured cash flow approach which aims to limit downside risk, while giving us the ability to **participate** in unlimited upside. It’s a bit like the trading equivalent of an equity-linked CD.

If you’ve been following along, I’m sure this sounds a lot like the The [Dog](../2025-09-27-automated-trading-strategy-103-the/index.md) & The [Cat](../2025-11-24-automated-trading-strategy-105-the/index.md) series, which is also a barbell strategy, but Strategy 106 is built on utility. In other words, I held ***shield*** tryouts. I took my best performing strategies through a four step gauntlet and only one emerged as the perfect companion to my spear.

Strategy 106 works because it’s the sole survivor of a massive vetting process. I didn’t just pick a strategy; I mined it from a pool of over 200 forward-tested candidates. The more strategies you throw into the arena, the stronger the champion that walks out.

<!-- paywall-break: everything below was behind the subscriber paywall -->

### ISO The Perfect Shield

To find our Shield strategy, I ignored the profit. Instead, I ran candidates through a **4-Step Gauntlet** designed to break them.

**Step 1: The Median Test (The Luck Filter)**

First, I looked at the median trade profit, not the average.

- The average is easily skewed by one massive “lucky” win.
- The median tells you what happens on a typical Tuesday.

Note that **the median is based on trade amount**.

The test: Median Trade > 0

I rejected any strategy with a negative median. If a strategy needs a Black Swan event to be profitable, it is a Spear, not a Shield. I needed a strategy that makes money on a normal day.

To understand why this is so important, and is often a trap for traders (old and new alike), imagine you are sitting in a dive bar with 10 friends. The average annual income in the room is $50,000.

Suddenly, **Elon Musk** walks in.

Mathematically, the average income of everyone in the bar just shot up a cool billion, but looking around the room, nobody *actually* has a billion dollars. The average is a lie. The median guy is still broke.

If you have a strategy with a median trade of **$100**, it means that **more than 50% of your trades made at least $100.** You aren’t relying on a few massive wins to pay for a hundred small losses. The base hit of your strategy is profitable. This is the definition of a robust edge.

Why not just use win rate?

Win rate ignores risk. A 90% win rate strategy can still bankrupt you.

If you find a strategy where the median is **$0** or negative, but the net profit is huge, **throw it away.** That strategy is a lottery ticket, not a business.

I created a median optimization in the NT8 Strategy Analyzer to help with this. The script forces the optimizer to ignore the total net profit and instead look for the trade that sits in the exact middle of your performance distribution. ***You can download the code for this at the bottom of this page as well.***

**Step 2: The MAE Stress Test**

I took our candidate strategies and simulated a hard $500 stop loss on every trade. I used MAE (Maximum Adverse Excursion) data—which tells us exactly how far a trade went underwater before it closed. When I applied the stop on the Shield strategy, its profit actually **increased**.

**Step 3: The Correlation Check**

I didn’t just want a profitable strategy; I wanted a stranger. I ran a correlation matrix between the Spear’s trades and every potential Shield.

- **Bad Shield:** Correlation > 0.5. (If the Hunter crashes, this bot crashes too. You double your risk).
- **Perfect Shield:** Correlation ~ 0.0.
- **The Result:** The Shield has a correlation of **0.01**. It is mathematically invisible to the Spear. They move like two separate warriors on the hunt. They don’t even make eye contact at drawdown.

**Step 4: The Monte Carlo Shuffle**

Finally, I didn’t trust the forward test order. Markets change. So I ran a Monte Carlo Simulation, shuffling the order of the Shield’s trades 1,000 times to create alternative histories.

- I asked: *“In the worst 5% of these trades, does the account survive?”*
- The Result: The combined portfolio survived every iteration with a drawdown I could stomach.

I didn’t pick the Shield because it made the most money. I picked it because it was the only one that **survived all four tests and stabilized the chaos.**

#### Under the Hood: How the Machine Works

Both strategies rely on the PFE indicator. Think of PFE as a chaos meter. It determines if price is moving in a straight, efficient line or zigzagging aimlessly.

The Spear’s Logic: It uses PFE in its raw form. If the efficiency of the trend is rising, it buys. It assumes that an efficient move will continue. It ignores price levels and focuses purely on the energy of the market.

The Shield’s Logic: It uses a derivative of a derivative. I applied a Double Stochastic oscillator to the PFE indicator. It waits for the efficiency to hit a statistical extreme (overbought/oversold) and then scalps the reaction. It’s not trading price; it’s trading the momentum of the trend’s efficiency.

This subtle difference in math is why they have 0.01 Correlation. One hunts the flow; the other hunts the extremes.

I wrote a master strategy script that acts as the portfolio manager. It watches both strategies internally and calculates the net position before sending the order to the broker.

- Spear says +1.
- Shield says -1.
- Strategy 106 says: 0.

We aren’t just hedging risk; we are hedging costs.

#### Final Thoughts

Strategy 106 works because it respects utility. It ensures survival by automating patience, which is a high utility function.

By pairing an uncapped momentum strategy (wealth creation) with a tightly capped mean reversion strategy (survival), I’m betting on the paradox.

You can download strategy 106 below.

As always, if you have any questions/comments/suggestions, please send me an email or leave a comment below.

Contact: Celan at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

#### Click [here](../../../downloads/gdrive/strategy106__1oRxoowgdxT1F00aW5Kby4nL-uPZRpHo9/Strategy106.zip "source: https://drive.google.com/file/d/1oRxoowgdxT1F00aW5Kby4nL-uPZRpHo9/view?usp=sharing") to download Strategy 106:

#### Click [here](../../../downloads/gdrive/medianoptimization__1aYXFAKqxeELNejujjqUDe2BG4G6ddPzO/MedianOptimization.zip "source: https://drive.google.com/file/d/1aYXFAKqxeELNejujjqUDe2BG4G6ddPzO/view?usp=sharing") to download Median Optimization Metric

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

---

How to use the Median Optimization Metric

- Open **Strategy Analyzer**.
- Select your strategy (e.g., Strategy7).
- In the settings on the right, look for **General > Optimization Fitness**.
- Select **MedianTradeMetric**.
- Run the optimization.

---

Indicators included in Strategy 106:

The strategy utilizes the following internal logic (calculated automatically):

- **PFE (Polarized Fractal Efficiency):** Used by both the Shield and Spear to determine trend efficiency.
- **Double Stochastics:** Used by the Shield to find overbought/oversold entry points within the trend.

**Strategy Properties:**

- **Calculate:** `OnBarClose`
- **Entries Per Direction:** `1`
- **Entry Handling:** `AllEntries`
- **Exit on Session Close:** `True` (30 seconds before close).
- **Bars Required to Trade:** `20`

**Grinder Parameters (The Shield)**

- DStop = 90
- Dsbottom = 10
- Period = 14
- GrinderStopLoss = 500

**Hunter Parameters (The Spear)**

- The Hunter logic is hardcoded to run on the 32-minute timeframe

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**
