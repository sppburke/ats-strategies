---
title: 'The ATS Portfolio Management Process: Using Raw Trade Logs To Train An Agentic Portfolio Manager '
subtitle: In an 8-week walk-forward test, the model produced a 78% win rate, 1.87 profit factor, and $662K net profit, with a max session draw-down of $41K.
date: '2025-07-15'
updated: '2025-07-17'
url: https://automatedtradingstrategies.substack.com/p/the-ats-portfolio-management-process
slug: the-ats-portfolio-management-process
post_id: 168089548
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Automated Trading Strategies
- ai agents
wordcount: 2720
comments: 0
reactions: 4
description: A field‑tested workflow you can replicate this weekend...
cover_image: images/581a3131-b0e7-44ad-a6ca-bf41170b0c7c_320x320.gif
---

# The ATS Portfolio Management Process: Using Raw Trade Logs To Train An Agentic Portfolio Manager 

*In an 8-week walk-forward test, the model produced a 78% win rate, 1.87 profit factor, and $662K net profit, with a max session draw-down of $41K.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-ats-portfolio-management-process) · 2025-07-15 · Newsletter · paid subscribers

***Important:** Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

I’m not just developing strategies—I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

I want to take a moment to thank all subscribers. After reviewing subscriber details, I discovered some of you have been with ATS for over three years. Time is precious, and I'm truly honored by your support. I hope to continue providing content that inspires you. Please continue sending me your success stories—they fuel both the discovery process and my desire to forge ahead.

On that note, today is special, particularly for long-time ATS members, some of whom started this journey well ahead of me. We're discussing portfolio management—specifically, strategy selection. As I mentioned previously, I beleive the holy grail of automated trading isn't a single strategy, but rather a [process](../../ats-research/2025-06-29-the-holy-grail-is-a-process-not-a/index.md). This post details the core of that process. While this isn't the only approach, it's highly doable given the potential payoff.

> **"If you do not know how to ask the right question, you discover nothing."**
>
> —W. Edwards Deming, father of the quality movement, Deming believed deeply in continuous improvement.

#### The Holy Grail Is A Moving Target

Initially, I searched for the holy grail in a single strategy—one rule set for all instruments and market regimes. About three years ago, I began pursuing a different type of holy grail. I introduced this concept in the [first Mudder Report](../../the-mudder-report/2021-11-02-is-the-holy-grail-of-automated-trading/index.md). Published on November 2, 2021, it suggested that the holy grail might be more moving target than static unicorn.

I know a few of you were with ATS four years ago when I first asked the question, and I'm honored you're still here today. I couldn't have done this without you. This post is our collective reward—it documents the nuts and bolts of *the process*.

#### ***The Process***

There are two main steps:

1. ***Start a forward test.*** The [first post](../../ats-research/2025-06-29-the-holy-grail-is-a-process-not-a/index.md) covered why forward test data matters. The data I've collected from forward testing is priceless. Using [ATS strategies](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) will give you a head start, but you can use ANY strategy—just get the forward test (live data on simulataed accounts) started.
2. ***Start looking for patterns.*** After collecting at least 30 trades (or three months) on any strategy, I began focusing on strategy selection based on patterns in the data. After testing over 100 patterns, nine rose to the top. I'm sharing those nine patterns with you today.

When I first started analyzing trade data, my approach was simple:

*"Give me every strategy that made > $1,000 and kept its worst intraday drawdown (Max MAE) under $2,000."*

Two filters and one static report that I was very proud of.

But as the weeks and years rolled by, my questions evolved. I knew what I wanted an answer to, but couldn't figure out how to conduct the analysis. Today, with the help of several LLMs and agentic frameworks, I can finally get those quesitons answered.

Certain questions revealed more than others. I turned these questions/filters into "badges"—each representing a different performance achievement. I'll explain what those are in a moment.

Put together, this system generated $662,000 in net profits with a 78% hit rate and a 1.87 profit factor in just under two months.

![](images/b70c1a57-1573-45ec-a029-ba676da1e443_1456x403.webp)

*Walk-forward test period: May 16 to July 11, 2025*

- Hit‑rate 78 % —Four winners for every loser.
- PF 1.87 —Each $1 lost was offset by $1.87 in gains.
- Max session draw‑down— -$41K –-Worst daily heat is 6 % of the gross gain, keeping the equity curve stress‑free.

Rejecting 80% of trades still leaves enough volume—on average **4–8 strategies per session**—to hit 78% winners and profit factor of 1.87 while scaling the net to $662K. Even when I feed the model every trade from January onward—nearly 8,000 trades in the forward window—the 78% win rate and profit factor hold. The system isn't cherry-picked; it scales.

#### **The Scale of What We're Dealing With**

Imagine if your trading system could observe itself, learn what's working, and automatically adjust position sizes based on real performance. Not through complex AI or black-box algorithms, but through intelligent filters that answer simple questions about market behavior.

That's exactly what I built. But here's the key: **This isn't a trading strategy—it's a strategy selection and position sizing system.** Think of it as a smart filter that sits on top of enabled strategies, deciding which ones to trade today and how much capital to allocate to each.

I'm not running just a handful of strategies. My system monitors **over 200 different strategy variations** across multiple markets and timeframes:

- Different instruments (NQ, GC, YM, ZB, etc.)
- Different timeframes (5-minute, 33 Heikin-Ashi, 42-minute line break, 2000 tick, dollar volume, point and figure, linebreak, price on volume)
- Different strategy types (momentum, mean reversion, breakout)
- Different parameter sets for each

Every day, the selection model evaluates all 200+ strategies (I add 10 strategy variations weekly) and answers one critical question: **"Which ones deserve my capital today?"**

On any given day, the system might select 5-15 strategies out of 200+ based on which ones show the strongest performance characteristics. This is what the current alert system is based on. *If you haven't already, please send in your strategy requests ([2 per](../../ats-research/2025-06-29-the-holy-grail-is-a-process-not-a/index.md) subscription).*

Picture it as the **Trading Strategy Olympics:** 200+ athletes competing daily, but only medal winners get to represent your portfolio. The more medals earned, the more capital allocated.

#### **Does the system work?**

Yes, but it's not foolproof. There are times I've followed the system and lost, but with a 78% win rate, the probabilities favor us. The system self-improves, updating weights on a rolling basis weekly. It produces one EOD report, but I'm hoping to make output real-time in Q3, which should improve win rates and hopefully uncover additional "badge-worthy" filters.

#### **Casting A Wider Net**

I trained on trade data from all forward tests from January to May 15. I then forward tested the final model on the remaining two months (May 16 to July 11, 2025), and the selection system maintained its 78% hit rate.

You might wonder: "How many trades actually made it into the 78% win-rate basket?"

The system rejects roughly 70% of candidate trades each night, leaving **4-8 "cream-of-the-crop" strategies** to carry capital. This keeps daily management simple while diversifying across momentum, scalpers, and calendar quirks.

This aggressive filtering is the secret sauce—we can afford it due to high portfolio trade count. The more strategies you trade, the more selective you can be, ensuring only the highest-quality setups get capital. Those filtered trades produced a 1.87 profit factor, $662K net profit, and a max session drawdown of $41K.

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

> **"In the old economy, it was all about having the answers. But in today's dynamic, lean economy, it's more about asking the right questions."**
>
> — [Warren Berger](https://warrenberger.com/), journalist and innovation expert who has studied how breakthrough ideas begin with better questions. Author of "A More Beautiful Question" and "The Book of Beautiful Questions," Berger has analyzed how designers, entrepreneurs, and creative thinkers use inquiry to solve problems and spark innovation. His work has appeared in Fast Company, Harvard Business Review, and Wired.

## **The Power of Asking the Right Questions**

If there's anything I've learned from working with 3-5 LLMs daily, it's that my only real constraint is knowing what questions to ask. This strategy selection system uses nine filters all derived from the most fruitful questions. These nine questions were discovered using reinforcement learning.

Each filter is a 'badge’ given to the strategy for achieving the desired performance. I have the system set to recommend other filters/strategies weekly, so there's always room for improvement, but this is where we are today.

**What are the filters?**

I asked dozens of questions. Some were recommended by LLMs, some by students, some by subscribers. In the end, these nine made the final team. These are the questions that cut through market noise to identify which strategies are worth betting on:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- "Is the curve still trending up?" *(WRA)*
- "Who's on fire right now?" *(MPC)*
- "Did something just break out cleanly?" *(K-Kick)*
- "Can I buy the dip?" *(DD-Compression)*
- "Who keeps ringing the cash register louder?" *(WAT ≥ 0.25)*
- "Show me trades that barely draw down." *(LMP)*
- "Does Tuesday undo Monday's pain?" *(Turnaround Tuesday)*
- "Is Week 1 the hot week?" *(Week-1 Momentum)*
- "Which curves just glide higher?" *(SmoothGrind cluster)*

These are the performance-based filters or **badges** that watch the strategy portfolio and make allocation decisions.

I ran a tabular Q-learner over dozens of candidate feature combos: ΔWR, PF thresholds, MAE z-scores, etc. The agent explored, tested payoffs, and discovered that badges like MPC and LMP were consistently profitable. Winning filters became deterministic (static) badges. The badge is retrained weekly—only the position sizing is adaptive (rebalanced nightly). After training, each filter was tested over a two-month period. These were the results:

![](images/f9a3d89b-f556-4617-8a62-bfa52e3d0abb_2318x1169.png)

*\*DD‑Compression never triggered in the 8‑week window because 5‑min ATR stayed above the 1.5× “calm” gate—risk filter doing its job.*

#### What the table tells us

- **WRA – Win‑Rate Acceleration** — **$46K profit (PF 1.8)**\
  *“Is the curve still trending up?”*\
  Fires when win‑rate jumps ≥ 15 pp and stays above 65%. You’re catching an equity curve that’s not just rising but **steepening**.
- **MPC – Momentum + Profit + Compression** — **$310K profit (PF 27)**\
  *“Who’s on fire right now?”*\
  Yes, that’s a profit factor of 27. This filter looks only at the last 20 trades: same win‑rate jump plus profit‑factor > 2.2. When this badge lights up, the strategy is **crushing it**.
- **K‑Kick – k‑Ratio Kick** — **$182K profit (PF 1.5)**\
  *“Did something just break out cleanly?”*\
  Spots a **smoothness pop**—the slope‑to‑noise ratio suddenly doubles while win‑rate stays above 60%. Even capped at 30% size, it printed the second‑largest dollars.
- **DD‑C – Draw‑Down Compression** — *inactive*\
  *“Can I buy the dip?”*\
  Requires a fresh draw‑down < 60 % of the last one **and** low volatility. ATR never cooled enough in this window, so the safety gate kept it off.
- **WAT ≥ 0.25 – Winner‑Amplitude Trend** — **$97K profit (PF 2.0)**\
  *“Who keeps ringing the cash register louder?”*\
  Each new winner must be at least 25% larger than the previous one—jackpots that grow in size, not just count.
- **LMP – Low‑MAE Profitable** — **$62K profit (PF 3.0)**\
  *“Show me trades that barely draw down.”*\
  Combines expanding winners (WAT ≥ 0.30) with tight risk (low MAE) and PF > 2.2. Ultra‑clean scalps that almost never hurt.

**MPC dominates** —$310K on only 215 trades, thanks to a PF **27**. **K‑Kick & WAT names** add breadth — $279K combined, good for trend days. **Calendar edges** (Turnaround Tue, Week‑1 Momentum) together chipped in $127K with a PF of ~ 2—solid diversifiers. **Low‑MAE badges** keeps the PF high (3.0) while contributing modest dollars and minimal heat.

#### **Self-Adjusting Position Sizes**

It's important to note that reinforcement learning was part of the research phase when I was testing the badges, but once a badge "graduates" into the nightly production run, its filter is frozen and RL shifts to a different job (position sizing). I like doing it this way because it helps with auditing. So RL serves two distinct roles:

- **Exploratory role** — helps discover which patterns are worth turning into badges.
- **Operational role** — after discovery, helps size badge trades night-by-night.

When I run the next research cycle, I might find a better threshold value or invent a whole new badge.

So RL explores, picks the keeper rule, freezes it, and hands it off for sizing. Instead of using fixed position sizes, the system automatically adjusts how much to trade based on what's actually working.

Think of it like having five specialized trading desks:

- **Desk A1:** Pure WRA trades (medium profit factor, decent volume)
- **Desk A2:** Pure MPC trades (sky-high profit factor)
- **Desk B:** Momentum with expanding winners
- **Desk C:** Hot-hand trades on winning streaks
- **Desk L:** Low-risk scalpers

Every night, the system looks at how each desk performed and adjusts tomorrow's allocations accordingly. Good performers get more capital, poor performers get less. No emotions, no biases—just pure performance-based allocation.

After training on raw, equal-lot performance, here's how capital flows. This weighting changes weekly:

- 38% to pure MPC trades (Desk A2) —highest quality edge
- 28% to momentum with expanding winners (Desk B)
- 14% to pure WRA trades (Desk A1) —the reliable workhorse
- 12% to low-risk scalps (Desk L)
- 8% to hot streaks (Desk C)

Sometimes a strategy hits the jackpot:

- Recent profit factor ≥ 2.8
- Win rate jumped 20+ percentage points
- Winners growing 40%+ each time

When this rare alignment occurs, the system multiplies the position size by 1.5x. It's like asking "Would you like to supersize that?" when every indicator screams YES. This happened twice during the test, and both times paid handsomely.

**The Complete Sizing Recipe**

Here's exactly how the system calculates position sizes each night:

1. Start with one unit (contract or mini-lot)
2. Multiply by the desk's weight (A1: 0.14, A2: 0.38, B: 0.28, C: 0.08, L: 0.12)
3. Apply risk adjustment (Sharpe² ÷ Max Drawdown)
4. Add 30% if the WAT badge is active
5. Add 20% if the Low-MAE badge is active
6. Cap at 30% if the pick came from K-Kick
7. Supersize by 1.5x if the rare R1 flag appears

**What About Overfitting?**

You may be asking: what about overfitting?

Overfitting means choosing rules or parameters that borrow information from the future—letting tomorrow's outcome influence today's decision. This reinforcement learning system never does that.

**What does RL do?**

Stripped of all math, reinforcement learning is a feedback loop:

- Takes an action (allocates capital to a signal)
- Observes the reward (next day's net P/L for that group)
- Updates its playbook so tomorrow's allocation tilts toward what paid and away from what hurt

Think of the RL approach as "learn-after-you-trade," not "fit-before-you-trade." Because it can't see into tomorrow, it can't cherry-pick tomorrow's winners. It simply reallocates capital toward the signals that just produced real dollars and away from the ones that didn't.

Every decision in the nightly list is made only with information that existed before the next session starts. There's no peeking into the future, no re-grading past losers as winners, and no "pick the best curve" trick.

This approach ensures the system isn't finding patterns that only exist in hindsight—it's adapting to what actually worked in real time, which is why it translated so well to live trading with the 78% win rate and $662K profit. No crystal ball, no future knowledge—just rewarding what worked and adjusting what didn't. The 78% win rate isn't luck—it's the result of 200+ strategies competing for capital, with only the medal winners making it onto the field.

Here's a diagram of the total process:

![](images/999cb263-d856-4dc8-a582-5fd38ec34eeb_2120x1800.png)

#### Bottom Line

Markets change. What works today might fail next month. That's why this system recalibrates every week using a 60-day rolling window. It's always learning.

This isn't some complex machine learning algorithm—it's simple threshold adjustments based on what the market is actually rewarding. If momentum strategies stop working, their badges turn off. If mean reversion comes back into style, those badges light up.

By splitting high-quality MPC trades (PF 33.2) from decent WRA trades (PF 1.9), I discovered something profound: **Capital follows quality**.

When I let each edge have its own bucket, the system naturally allocated 2.7x more capital to MPC trades. No manual override needed—just pure performance driving allocation. This single change improved the overall profit factor by 6% while maintaining the same high win rate.

You don't need complexity to succeed in trading. You need:

- Good strategies (your trading systems)
- Smart selection (badges)
- Adaptive sizing (self-tuning weights)
- Discipline to follow the system

By asking nine simple questions and letting performance dictate position sizes, I built a selection system that outperformed most hedge funds. Sometimes the best trading systems aren't the most sophisticated. They're the ones that capture market truth in the simplest possible way.

If you have any questions, please send me an email.

**Contact:** Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)
