---
title: 'The APM Race: 46 Automated Portfolio Managers, 120,000 Trades, and Some Hard Truths'
subtitle: Maybe this can't be done
date: '2026-02-15'
updated: '2026-02-16'
url: https://automatedtradingstrategies.substack.com/p/the-apm-race-46-automated-portfolio
slug: the-apm-race-46-automated-portfolio
post_id: 188037232
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2264
comments: 0
reactions: 3
description: Maybe this can't be done
cover_image: images/d235deac-765b-4d45-bd53-ee2aa591fdb5_2816x1536.png
downloads:
- file: downloads/gdrive/pm-maryam-v2__1scmXsyoqrYlgFRLsdZqmA2faILwXidyG/PM_Maryam_v2.zip
  source: https://drive.google.com/file/d/1scmXsyoqrYlgFRLsdZqmA2faILwXidyG/view?usp=sharing
---

# The APM Race: 46 Automated Portfolio Managers, 120,000 Trades, and Some Hard Truths

*Maybe this can't be done*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-apm-race-46-automated-portfolio) · 2026-02-15 · Strategy Descriptions · paid subscribers

*This is not financial advice. I’m sharing the results of a live forward test experiment — not a recommendation to trade, invest, or replicate any of this. Past performance doesn’t predict future results. These are simulated accounts running on live market data. There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

I’ve been running 46 Automated Portfolio Managers head-to-head since January 4th. Each one sits on top of the same pool of child strategies. Same signals. Same market. Different brains deciding what to trade and when.

After 120,173 trades across 33 days, here’s how they did:

- 6 out of 46 APMs finished in the green. That’s a 13% survival rate.
- The winners made $361,037 combined. The losers gave back $2,798,788. If you ran every APM as a portfolio, you would be down $2.4 million. That’s not a typo.
- Here’s what the leaderboard looks like after five weeks:

  ![](images/415a4e36-356a-45f8-a3d6-9a5078a68c29_896x408.png)

This is beyond unimpressive.

Here’s where it gets interesting (and even more painful).

Tomas peaked at $756,294 on January 14th. Ten days into the experiment, one APM was three-quarters of a million dollars in profit. Then the market shifted, and Tomas gave back $630,000 over the next three weeks, finishing at $126,720.

Still the winner. Still profitable. But that drawdown tells you everything about the fragility of the edge.

Now if I had any sense at all, I would have focused on getting the mechanics of one PM down first, but in true Celan fashion I built over 40 APMs (because I’m insane); every one of them flawed in the same ways.

I spent the last two weeks cleaning results. I have a small group of testers (please let me know if you would like to join), but the process is slow and painful. None of this is unusual for a first-generation experiment, but it does mean the v1 results need an asterisk. The winners still won and the losers still lost, but the magnitude of both was inflated.

How?

After two weeks of digging through output logs, I found the problem. It appears as though the first wave of PMs had a contamination problem. NinjaTrader fires execution events for internal housekeeping: things like **Close position**, **Stop loss**, and **Profit target**. These aren’t real strategy signals, but v1 treated them as entries and copied them. On top of that, some PMs were copying *each other’s* signals, creating cascade chains—some were five levels deep. Depending on the PM, 40–63% of all trades were pure junk.

#### Wave 2

At the end of March Ill be starting the process over again with the second wave. These are the core fixes I’ll be making:

- **Blocked Entry Tags** — a shared blocklist rejects Close, Stop loss, Profit target, Synchronize, and other system noise before it ever reaches the PM’s decision logic.
- **Anti-Cascade Filter** — every PM now checks for all known PM prefixes and drops them immediately.
- **Exit Signal Filter** — tags starting with “Exit” or ending with “_EXIT” are blocked. These are exit instructions, not entry signals.
- **IsExitOnSessionCloseStrategy = false** — PMs no longer flatten their own mirrored positions at session close.

The goal: zero cascade contamination across the entire ecosystem.

Now you might be asking: if we’re blocking exit-named signals, how does the PM know when to close a trade?

The answer: PMs don’t exit by tag name. They exit by watching the child strategy’s position go flat. Every time an execution fires, the PM checks: “Was this child long 1 MNQ a moment ago, and is it flat now?” If yes, close the position. It doesn’t matter whether the child exited because of a stop loss, a profit target, or a regime change. The PM just follows the position state.

The exit signal filter solves a different problem entirely. Without it, when a child fires an exit tagged “Exit_RegimeChange” or “Close position”, the PM could accidentally interpret that as a brand new entry signal and open a phantom position going the wrong direction. The filter prevents that confusion.

These five APMs all sit on the same child strategies, watching the same signals on the same instruments. They diverge completely in how they decide what to copy. Understanding the differences is where the real learning happens.

Let’s get into it…

The five survivors range from 475 trades to 19,242. From profit factors of 1.05 to 1.72. The only thing they have in common is that they're still standing.

### #1 — Tomas ($126,720 | 19,242 trades)

Tomas is a [Tobacco Plant](../2026-01-03-introducing-tobacco-plant-an-automated/index.md) variant— the most aggressive version. His core logic is a rolling profit factor filter with HMM integration. He watches the portfolio-wide rolling PF over a 20-day window with a threshold of 1.5. When the portfolio is in “Grinder” mode (PF above threshold), he copies aggressively. When it drops into “Moth” mode, he filters.

Unlike the simpler Tobacco variants, V5 layers on HMM state classification to detect regime shifts probabilistically, and uses tiered Grinder thresholds— “Premium” (WR≥65%, PF≥1.5) and “Power” (WR≥55%, PF≥1.2)— with different sizing for each. He also runs an adaptive position sizing formula rather than binary copy/filter.

### #2 — Tomas V5 ($81,743 | 2,084 trades)

Same Tobacco Plant V5 codebase as Tomas, but with tighter parameters. The key difference: V5 doesn’t use the Max Mirror sizing feature, capping it at 1:1 copying. Where Tomas scaled up during Grinder states, V5 stayed flat at one contract per signal.

Same 20-day rolling window, same PF threshold of 1.5, same HMM integration, but the absence of position scaling meant far fewer trades (2,084 vs 19,242) and a much better profit factor.

This is the single most important comparison in the entire race: same brain, different aggression, dramatically different risk-adjusted returns. V5 made less in absolute terms, but with 90% fewer trades and a fraction of the drawdown.

### #3 — Maryam ($60,146 | 475 trades)

Completely different philosophy. Maryam is a LossPatternHMM — she doesn’t try to identify when to trade. She tries to identify when NOT to trade.

Her HMM has four hidden states based on loss behavior:

- **Steady Stream** (State 0): Normal portfolio operation — losses happen but at manageable intervals
- **Isolated Losses** (State 1): Healthy, rare losses with long gaps between them
- **Clustering** (State 2): Losses bunching together — a warning signal
- **Loss Trap** (State 3): Self-reinforcing loss spiral — once you’re in it, you stay until a cooldown period expires

She monitors time gaps between losses, rolling loss magnitude, and consecutive loss counts. When she detects Clustering or a Trap, she stops copying entirely and ghosts trades to see what would have happened.

The result: only 475 trades — the fewest of any profitable APM, but the highest profit factor at 1.72. She made money by not making trades.

### #4 — Teodora V2 ($58,463 | 3,244 trades)

Teodora V2 is another Tobacco Plant derivative, but from a different branch of the family. She uses the same rolling PF framework and Grinder/Moth binary classification, but with distinct parameter tuning. The key differences from Tomas: she runs more sophisticated exit logic beyond the standard mirror-close approach.

At 3,244 trades, she sits between Tomas’s aggression and V5’s restraint — a middle path that produced consistent returns without the extreme peak-to-trough swings.

### #5 — Nikolai ($28,620 | 1,166 trades)

Nikolai thinks about markets in a fundamentally different way than everyone above him. Inspired by how LLMs process language, Nikolai treats market micro-structure as a “language” where price returns, volume, and volatility are discretized into tokens.

He builds n-gram sequences (4 tokens long) from 1-minute bars and maps those sequences to historical strategy performance. When a familiar token pattern appears — one that historically preceded good strategy performance — he copies. When the pattern is unfamiliar or historically negative, he filters.

His pipeline: raw bars get discretized into quantile-based buckets (5 return × 3 volume × 3 volatility = 45 possible tokens per bar), then assembled into 4-gram sequences, then looked up against a calibration window of 100 bars to make a copy/filter decision. He adapts as he learns, recalibrating the quantile boundaries and n-gram associations over time.

At 1,166 trades, Nikolai is moderately selective. His PF of 1.05 is the thinnest edge of the five winners — he barely survived. But the concept itself is novel: no one else in the race is treating market data as a language problem.

### The Comparison

![](images/35228d7c-3d55-4b0d-b069-146299a20522_913x516.png)

Three fundamentally different philosophies produced profitable results. The million dollar question is if they will continue this performance with the new upgrades.

The fact that loss-avoidance produced the best risk-adjusted returns by a wide margin is the headline here I think. Maryam didn’t need to find winners. She just needed to avoid losers.

## What We’ve Learned So Far

Now take these lessons learned with a grain of salt because 40 to 60% of trades were just contamination noise that were not in the logic design, but they might be helpful as a whole:

- **Most filtering doesn’t add value (yet).** 40 out of 46 made things worse. The meta-strategy layer added complexity without edge.
- **Selectivity beats volume.** Maryam at 475 trades had the best risk-adjusted return. Tomas V5 with 90% fewer trades than Tomas avoided the $630K drawdown. The edge isn’t in the child strategies — it’s in the PM’s willingness to sit out.
- **Loss avoidance beats edge detection.** Maryam didn’t find the best strategy. She avoided the worst conditions. Detecting deterioration outperformed identifying opportunity.

**But this first experiment isn’t a failure.** We found Maryam (***available to all subscribers for download below***). We found a clear separation between aggressive and selective Tobacco variants. We found that treating market data as a language (Nikolai) can produce edge, even if barely. We now know that loss-pattern detection outperforms regime classification. These are insights I couldn’t have gotten from backtesting alone. And as it turns out, a good chunk of the losses were phantom trades that should never have fired.

The version I'm sharing is v2, with all the contamination fixes. I'll be running v3 (adds a daily risk-adjusted budget) and v4 (adds instrument-level state tracking) alongside it. The instrument-level tracking could be a game changer.

## What’s Next: The Second Experiment

We’re starting over.

Every PM is being rebuilt as a v2/v3 with a shared set of core fixes: blocked entry tags that reject system noise before it reaches the decision logic, an anti-cascade filter that drops all known PM prefixes immediately, exit signal filtering, and proper session close handling. Zero cascade contamination across the entire ecosystem.

You will also have the ability to create different ‘groups’ of child strategies so you can run different strategy groups using the same PM. For example:

- `SimAccount*` — matches all SimAccount name types, ie, SimAccount1, SimAccount23, etc.
- `Sim10*` — matches Sim101, Sim102, etc.
- `*NQ*` — matches anything containing NQ
- `Sim*NQ` — matches SimAccountNQ, Sim1NQ, etc.

I’m making this experiment open.

The experiment begins March 1. Next week I'll publish the child strategy list and four additional APMs. That gives you five APMs total and enough time to get set up. In the meantime, download Maryam below and get familiar with how she works.

If you’re running NinjaTrader 8 and want to participate, I’ll share the child strategies (click [here](../2021-08-06-strategy-descriptions/index.md) for links to all strategies), the PM configurations, and my weekly trade data so you can run the same experiment on your own machine and compare results. Same 10 strategies. Same 4 PMs. Same market. Different machines, different data feeds. We’ll see if the results replicate.

### Final Thoughts…

Wave 1 was messy, expensive, and exactly what I needed. Wave 2 is about testing whether those lessons hold up **when the plumbing actually works.** March 1. Same signals. Same market. Let's see what happens.

If you have any questions feel free to reach out directly: \
Contact [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### PM Maryam Download

**Automated Portfolio Manager Maryam v2** is available to paid subscribers: click on the button below.

<!-- paywall-break: everything below was behind the subscriber paywall -->

**[Download PM Maryam_v2](../../../downloads/gdrive/pm-maryam-v2__1scmXsyoqrYlgFRLsdZqmA2faILwXidyG/PM_Maryam_v2.zip "source: https://drive.google.com/file/d/1scmXsyoqrYlgFRLsdZqmA2faILwXidyG/view?usp=sharing")**

**Setting Up Maryam v2**

1. **Create a sim account** for Maryam in the NinjaTrader Accounts tab. Name it whatever you want — `SimPMMaryam`, `SimPMTest`, etc.
2. **Add the strategy** to a chart (any instrument, any timeframe — she doesn’t use price data, she watches account executions).
3. **Configure these settings:**

![](images/f41ae643-e002-42a3-b3ee-2039122b89be_978x464.png)

4. **Enable the PM before the strategies.** You should see startup output confirming how many accounts she’s watching and that your license is valid.
5. **Verify in the Output window.** When child strategies start trading, you’ll see `✓ COPY` or `✗ FILTER` for each signal, along with the current loss state.

**Common issues:**

- “Watching: 0 accounts” — your Source Account Prefix doesn’t match any active accounts. Check spelling.
- “INVALID LICENSE KEY” — paste the key exactly as provided, no extra spaces.
- No signals appearing — make sure your child strategies are actually running and generating trades on the accounts you’re watching.

---
