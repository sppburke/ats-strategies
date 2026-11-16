---
title: 'Automated Trading Strategy 105 (The Cat): What Wall Street Trading Drills Taught Me About Building Better Algorithms'
subtitle: 'The Dog: Where to trade; The Cat: When to trade '
date: '2025-11-24'
updated: '2025-11-24'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-105-the
slug: automated-trading-strategy-105-the
post_id: 179734752
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '105'
wordcount: 2232
comments: 0
reactions: 10
description: 'The Dog: Where to trade; The Cat: When to trade'
cover_image: images/cf6cb370-9751-4fac-a029-927ad87bc237_400x225.gif
downloads:
- file: downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/Strategy105.zip
  source: https://drive.google.com/file/d/1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/view?usp=sharing
---

# Automated Trading Strategy 105 (The Cat): What Wall Street Trading Drills Taught Me About Building Better Algorithms

*The Dog: Where to trade; The Cat: When to trade*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-105-the) · 2025-11-24 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

> **“We spend an extraordinary amount of time waiting for the world to behave sensibly.”**
>
> -Alan Watts

Twenty-five years ago, fresh out of college at JPMorgan, you couldn’t tell me anything. I was on the Investment Banking side —my training was all Excel models, DCF valuations, and making sure balance sheets balanced to the penny. We were trained by the best ([The King of Valuation](https://substack.com/@aswathdamodaran?utm_source=global-search) who apparently does not age). Our training sessions were calm, orderly, classroom-like.

The Sales & Trading floor? It was a completely different world.

One day during the training program, I ran into a college classmate who had gone to the trading desk. I asked how his training was going.

He looked exhausted. “Today’s drill was insane,” he said. “They made us lose money.”

I laughed. “You mean you lost money trying to make it?”

“No,” he said. “The assignment was to **lose money**. Deliberately.”

That conversation stuck with me. It confirmed something that makes perfect sense all these years later: **the best trader training goes against human nature.**

While we Investment Banking analysts were learning conventional skills — financial modeling, company analysis, presentation decks —the Sales & Trading folks were learning how to become market psychopaths —getting put through psychological drills designed to break their intuition and rebuild it.

Another classic drill is called **The “Flip It”.**

- **The Setup:** You’re trading live. You’re Long NQ, up money, convinced it’s going higher. A senior trader taps your shoulder and says: “Flip it.”
- **The Challenge:** You have 5 seconds to close your Long and open an equal-size Short.
- **The Trap:** Your brain screams “NO! I’m making money.”
- **What It Teaches:** Mental agility. If you hesitate, you’re married to your trade. The goal isn’t to profit on the short. The goal is to see if you can kill your emotional attachment instantly.

Why does any of this matter to algorithmic traders? New traders (and most high frequency algos) share the same flaw: **they can’t sit still**. Every signal looks like an opportunity. Every change in price demands action.

Where **[The Dog](../2025-09-27-automated-trading-strategy-103-the/index.md)** teaches you to go against your intuition, The Cat teaches that **most extremes aren’t extreme enough** through one simple rule, The Cat only trades when price is right.

> Note: Strategy 77 has the same “extreme” logic as Strategy 105. Strategy 77 is one of my favorite strategies because of its continued high performance. The three variations I’m running this quarter are up $35K on 23 trades with a profit factor of 7.22. I will be emailing both Strategy 77 and 83c to all subscribers on December 25.
>
> **[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

**This strategy is a complement to [Strategy 103, The Dog](../2025-09-27-automated-trading-strategy-103-the/index.md).** I created The Dog to help new traders. New traders love to buy breakouts and sell breakdowns. They chase momentum. They buy high and hope it goes higher. This makes sense in trending markets, but it’s death by a thousand cuts for a ranging or highly volatile market. The Dog teaches you to go against your intuition, entering when it feels wrong. It is a clinic that shows you where to trade.

But here’s what The Dog doesn’t teach: **when NOT to trade**.

### Strategy #105: “The Cat”

![](images/82162a0e-c8c2-4d27-8bca-c3995e4b8c72_400x225.gif)

> Expecting people to act like you is like expecting the cat to bark because you’re in the mood for a dog.
>
> -Alan Watts

Here’s what Strategy 105 looks like in practice. This is a forward test (live data on a simulated account) from September 21 to November 21, 2025 on NQ futures:

**Performance Stats for Strategy 105: The CAT**

- **Net Income:** $29,740
- **Total Trades:** 39
- **Profit Factor:** 1.98
- **Average Per Trade:** $763

The Cat is the same core concept as The Dog, but it is **ruthlessly selective** about when it bothers to trade.

I like to run both concurrently.

**Why?**

They teach complementary lessons:

- **The Dog:** Where to trade
- **The Cat:** When to trade

Together, they cover more scenarios than either alone.

**My allocation:**

- 60% to The Cat (quality over quantity)
- 40% to The Dog (don’t miss opportunities)

Some days The Dog outperforms. Other days The Cat does. Over time, having both produces better risk-adjusted returns than either alone.

You can download The Dog [here](../2025-09-27-automated-trading-strategy-103-the/index.md). **The complete C# strategy file for The Cat is available to subscribers for download below.**

Let’s dive into what makes The CAT so selective.

#### Cat Vs Dog

You’ve likely seen a cat wiggle its hindquarters before a pounce. Bio-mechanically, this is the cat testing the ground for traction to ensure maximum force transfer. They are calibrating their footing before committing capital.

Field studies of wild cats (like leopards and cougars) show they will stalk prey for over an hour, inching forward in silence. However, if the prey simply *looks* in their direction—even without spotting them—the cat will often freeze and abandon the hunt entirely. They take a small loss (time) rather than a large loss (energy/capital) on a bad probability.

<!-- paywall-break: everything below was behind the subscriber paywall -->

Indoor cats often make a chattering sound when they see a bird through a window. Biologists believe they are rehearsing the kill bite (the jaw movement) without actually expending the energy to hunt. They are constantly paper trading—practicing their execution and keeping reflexes sharp—without risking their safety on a trade they know they can’t reach.

We can learn a lot from cat behavior on the hunt for the holy grail of automated trading strategies, but before I tell you the main feature that makes The Cat special, let’s revisit The Dog.

The Dog places entries at Bollinger Band boundaries when price is in the zone. It never sleeps, never hesitates, never second-guesses. In fast-moving futures markets like NQ, opportunities can disappear in seconds. The Dog doesn’t miss them because it’s always watching, always ready. It has no analysis paralysis.

The Dog participates in every potential mean reversion setup. More swings = more chances to profit.

- Price touches lower band → Buy
- Price touches upper band → Sell
- Target: Middle of the bands

What’s the biggest challenge when trading The Dog?

NQ can sometimes trend hard for an hour or more -- institutional accumulation, news-driven momentum, whatever. The Dog will continue placing counter-trend entries. Mean reversion works great in range-bound markets. It gets destroyed in trending markets. The Dog has no way to tell the difference. It is **married** to its mean reversion thesis and can’t recognize when market conditions have fundamentally changed.

**What if The Dog could wait…**

Not be perfect. Not catch every move. But avoid the obvious bad setups.

Because The Dog trades at ANY distance from middle, the quality of entries varies wildly. Some entries catch -80 point drops (80% from middle), others catch -40 point dips (40% from middle).

The problem? They’re treated identically.

The further from middle, the better the trade quality (in general). But The Dog trades them all equally.

**The Cat’s approach:** Only trade the 63%+ setups (the 73% win rate, $620 avg profit tier).

**The formula:**

- Distance from middle = Current Price - Channel Middle
- Channel width = Channel Middle - Channel Edge
- Distance % = (Distance from middle ÷ Channel width) × 100
- IF Distance % ≥ 63% → Consider trading
- IF Distance % < 63% → Don’t trade

**Why 63% specifically?**

Through optimization and forward testing, 63% emerged as the sweet spot:

- Too low (50%): Trades too often, quality drops
- Too high (75%): Misses too many good setups
- 63%: Perfect balance of selectivity and opportunity

Another issue with The Dog is capital efficiency. It makes a lot of trades so it is always in a position. This might sound good (that employee that is always working), but it means capital is tied up in mediocre setups.

The Cat also makes bigger plays. For example:

**The Dog:**

- Entry: 19,930 (lower edge)
- Target: 20,000 (middle)
- Profit potential: 70 points = $1,400

**The Cat:**

- Entry: 19,930 (lower edge)
- Target: 20,100 (opposite edge!)
- Profit potential: 170 points = $3,400

It targets the full channel width, not just the middle. When you’re entering at a genuine extreme (63%+), the reversion is often powerful enough to reach the opposite side

**But doesn’t this fail more often?**

Yes! That’s why The Cat uses partial targets. I find these to be very helpful. Here’s an example of The Cat’s two-target system:

- Entry: Buy 4 contracts at 19,930
- Target 1 (56% of position): Channel middle (20,000)
- Exit 2.24 contracts at 20,000 for +$1,568
- Lock in profit quickly
- Target 2 (44% of position): Opposite edge (20,100)
- Let 1.76 contracts run to 20,100 for +$2,992
- If price makes it, huge profit
- If not, you already banked 56% at middle

The Cat’s approach generates ~2× the expected value by targeting opposite edge with partial profits. You don’t put all chips on one outcome. You scale out, taking chips off the table as you go. This is built-in portfolio management.

The Cat also has wider stops to accommodate larger targets. Because you’re only trading at +63% (genuine extremes), the wider stop is justified. You’re not giving room to mediocre setups —you’re giving room to high-probability setups.

One final feature of The Cat that is very powerful is the use of trailing stops, especially when mean reversion setups become trends. The trailing stop captures those big moves while protecting profit. **The Dog** exits at middle (20,000) regardless, making $1,400 and watching price run to 20,100 without him. **The Cat** trails the stop, capturing the full 170-point move for $3,400.

Okay, so we’ve covered the 63% distance rule, opposite edge targets, wide stops, and trailing stops. There’s one more critical difference: The Dog uses Bollinger Bands, The Cat uses Linear Regression Channels.

This matters more than you might think.

Bollinger Bands measure the standard deviation of price from moving average. The standard deviation measures how much price is *deviating* from its average right now. When a volatile bar hits, the bands expand instantly. So a price that was at 65% distance from middle suddenly becomes 50% distance—not because price moved, but because the bands moved. The extreme reading becomes unstable.

Linear regression measures the trend line (regression) with ATR-based bands. The key difference: ATR is smoothed over 14 periods so one volatile bar doesn’t dramatically change the ATR. The smoothed ATR keeps the channel width stable bar-to-bar. The 63% threshold means the same thing today as it did yesterday. When price hits that level, you know it’s a genuine extreme relative to a consistent baseline—not just a momentary reading that’ll disappear next bar.

#### Final Thoughts

![](images/ad0080aa-0131-457b-ba72-a36dff076817_1340x1218.png)

Twenty-five years ago, my classmate learned more about making money by trying to lose it than from any conventional training. That’s the power of counter-intuitive learning.

**The Dog teaches: The Bond of Return.** Just as a dog may roam to explore but always circles back to your side, price eventually returns to the average. The Dog teaches you to trust this connection rather than chasing after rare breakouts. It is the confidence to buy low and sell high, knowing the market will eventually come back home to you.

**The Cat teaches: The Discipline of the Ambush.** The Cat is a sniper that refuses to chase. Biologically, it calculates the perfect angle and will abandon a hunt if the odds aren’t right. It teaches you that doing nothing is an active strategic position, and that preserving your capital (energy) is just as important as the kill.

**Together they teach the Yin and Yang of markets.** You need the Dog’s active engagement to trust the range, and the Cat’s cold restraint to survive the trend.

---

As always, if you have any questions/comments/suggestions, please send me an email or leave a comment below. If you’re a JPMorgan alum who remembers these drills, I’d love to hear your stories.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

### Click [here](../../../downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/Strategy105.zip "source: https://drive.google.com/file/d/1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/view?usp=sharing") to download Strategy 105 The Cat:

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

---

**For NinjaTrader 8, you’ll need:**

**Indicators (all built-in):**

- LinearRegression (for middle line)
- ATR (for band width)
- SMA (alternative middle line)
- Bollinger (if using Dog approach)

**Strategy Properties:**

- Calculate = Calculate.OnEachTick;
- EntriesPerDirection = 10; // Allow scaling
- EntryHandling = EntryHandling.AllEntries;
- StopTargetHandling = StopTargetHandling.ByStrategyPosition;
- BarsRequiredToTrade = 50;

**Key Parameters (Strategy 105: The CAT defaults):**

- // Channel

  - ChannelType = LinearRegression
  - ChannelPeriod = 30
  - ChannelMultiplier = 5.0
- // Entry

  - MinDistanceToMiddlePct = 63.0
- // Scaling

  - BaseQuantity = 1
  - ScaleLevels = 2
  - ScaleQtyMultiplier = 1.5
  - ScaleDistancePct = 20.0
- // Risk Management

  - StopLossType = ATRBased
  - StopLossMultiplier = 3.9
  - UseTrailingStop = true
  - TrailTriggerATR = 2.0
  - TrailDistanceATR = 3.0
- // Targets

  - TargetType = OppositeChannelEdge
  - PartialTargetPct = 56.0
  - UsePartialTargets = true
- // Filters (optional, not used by default)

  - UseTrendFilter = false
  - UseVolatilityFilter = false\

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**
