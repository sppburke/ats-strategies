---
title: 'It''s Alive! Automated Trading Strategy #104 (HMM-Dual Layer)'
subtitle: This strategy made $10K in two weeks on 25 trades in forward testing
date: '2025-10-31'
updated: '2025-10-31'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-104-hmm
slug: automated-trading-strategy-104-hmm
post_id: 175650361
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '104'
wordcount: 1698
comments: 0
reactions: 7
description: This strategy made $10K in two weeks on 25 trades in forward testing
cover_image: images/a1295270-bed2-4661-aba9-8a74b62c7535_512x288.gif
downloads:
- file: downloads/gdrive/strategy104__1AOaP9N8HFOwKdYzjLEmAjslZGHiR8DsA/Strategy104.zip
  source: https://drive.google.com/file/d/1AOaP9N8HFOwKdYzjLEmAjslZGHiR8DsA/view?usp=sharing
---

# It's Alive! Automated Trading Strategy #104 (HMM-Dual Layer)

*This strategy made $10K in two weeks on 25 trades in forward testing*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-104-hmm) · 2025-10-31 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m not just developing strategies—I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

**October 31, 2024** - Exactly one year ago, on Halloween night, I shared [Strategy 87](../../strategy-descriptions/2024-10-27-automated-trading-strategy-87-machine/index.md) with you. I called it “The Trader’s Homunculus”. It was a blueprint for creating artificial trading intelligence using a nine-factor opportunity matrix. Like the alchemists of old, I was attempting to embed decision-making consciousness into code.

Strategy 87 had intelligence —optimized weights that prioritized market context over technical indicators—but it lacked one crucial element: **adaptability**.

The system couldn’t learn. I had to tell it what mattered. The weights were fixed, determined by historical optimization. It was, in the truest sense, a proto-AI —the form of intelligence without the spark of life.

**October 31, 2025** —Tonight, exactly one year later, the homunculus opened its eyes. This Halloween, I’m sharing what happens when you stop trying to create intelligence and instead give your system the tools to DISCOVER it.

The alchemists of old failed not because transmutation was impossible, but because they were trying to impose their will on nature rather than understand nature’s hidden patterns. Isaac Newton spent decades on alchemy, but his lasting contribution came from discovering the laws that were ***already there*** —gravity, motion, light. He stopped trying to create and focused on discovery.

## The Spark of Life

![](images/5fb764a5-746a-4d8e-a749-ce579910683c_512x288.gif)

Last Halloween, I ended the post with this vision:

> *“I’d like to let the model discover its own version of the matrix, based on its assessment of which factors drive performance under different markets.”*

That is the alchemical dream —not to impose structure, but to discover it. Not to tell the system what states exist, but to let it reveal them through experience.

The problem? I was still thinking like a traditional trader. I was modeling **markets** instead of **behavior**.

Then I found Leonard Baum’s principle:

> *“The structure exists in the data. The algorithm’s job is to reveal it, not impose it.”*

And I found Jim Simons’ secret:

> *“Our entire premise was that human actors will react the way humans did in the past... we learned to take advantage.”*

Notice he didn’t say “prices will move like they did.” He said “human actors will **react**.” Behavioral patterns, not price patterns.

This isn’t semantic hairsplitting. It reveals how Renaissance thinks about markets: they’re not modeling prices directly. They’re modeling behavior through its effect on performance.

Tying back to [Part 1](../../ats-research/2025-08-06-from-codebreaking-to-market-mastery/index.md), public information suggests Renaissance Technologies:

1. **Doesn’t predict prices** — They predict STRATEGY PERFORMANCE (trade outcomes, not price movements)
2. **Uses HMM extensively** — But on order flow, trade outcomes, execution patterns
3. **Runs 200+ strategies** —Each optimized for specific performance regimes

#### Strategy 104: How Exactly Does It Work?

Before getting into how the strategy works, let’s look at forward test performance over the last two weeks:

![](images/c6f75709-7cc5-4846-8e06-e059c77fed52_3363x1563.png)

As you can see the strategy made just under $10K with 25 trades. It has a win rate of 68%, max drawdown of $2K, average MAE of $500 and a profit factor of 3.90.

Here’s a breakdown of trades by day.

![](images/418c1ead-59d2-4414-8e0d-ec1e997fdc35_3725x607.png)

You can download Strategy 104 at the bottom of this page.

I’ve had a good amount of feedback from some of you saying that HMM doesn’t work. It didn’t work for me either—-at first. And, this is only a few weeks of forward testing, but there ***are*** some things you can do to make the algorithm more “automated-trading” friendly.

For this strategy I used the following algorithm, feature set and trade count requirement:

<!-- paywall-break: everything below was behind the subscriber paywall -->

**Algorithm used:** Gaussian Hidden Markov Model via Python’s hmmlearn package

- **Feature Set (Rolling 20-Trade Window):**

  - Average P&L per trade
  - Standard deviation of P&L
  - Win rate
  - Sharpe ratio
- What are the thresholds:

  - **High Edge:** Mean P&L > $300 AND Sharpe > 0.1
  - **Low Edge:** Mean P&L < $100 AND Sharpe < 0.05 AND Win Rate < 42%
  - **Drawdown:** Mean P&L < -$200 AND Sharpe < -0.05

These aren’t arbitrary. They were derived from the HMM analysis in [Part 3](../../ats-research/2025-10-10-hidden-states-found-part-3/index.md) by looking at the emission probabilities —what observable patterns each hidden state tends to generate.

**Why 20 trades?**

- Enough history to detect regime shifts, but not so much that it lags.
- Adjustable per strategy frequency

I then tested 2-6 hidden states and selected the optimal number. Four distinct states were discovered.

### The States Discovered

![](images/8f1d6242-e195-4b46-860c-fc3482cbb8f6_937x236.png)

**This isn’t bad. There’s a clear edge in State 2 “High Edge State”, but it still only has a profit factor of 1.65.**

#### Hybrid HMM—Session-based States

What I decided to do is take a hybrid approach which creates states out of the combination of state and session. The session acts as a behavioral anchor.

What happens to the profit factor matrix when you cross state and session state?

![](images/c4fee621-25d0-43d9-aa66-90f47532c93a_928x435.png)

We’ve got much lower trade counts per state, but higher profit factors. Neutral states actually perform better in the Overnight and European markets than high edge in the Overnight and Asian markets.

**Same state. Different session. $1,330/trade difference.**

- High Edge State + US Close = +$1,019/trade
- High Edge State + Overnight = -$311/trade

Sessions don’t predict states, but they dramatically modify how states perform. Why? Because sessions represent different institutional behavioral regimes:

- **US Close:** Deadline pressure, forced participation, settlement flows
- **Overnight:** Thin liquidity, information asymmetry, low commitment
- **European:** Building positioning ahead of US open

Same internal edge (High Edge State), but different external behavioral regime (session) = opposite outcomes.

**This is why I refer to this approach as a dual layer hybrid:**

1. **Hidden Performance States** (Layer 1) - Where is your strategy?
2. **Session Behavioral Regimes** (Layer 2) - Where is the market?

Only trade when both the hidden and session align favorably.

Sessions aren’t just “time of day” —they’re **behavioral regimes of market participants.**

**If you only used Performance States:**

- You may know *when* you have edge
- But not *how much* edge
- Result: you leave profit on the table

**If you only used Session Behavioral Regimes:**

- You would know *which* sessions historically performed well
- But not whether you’re currently in a favorable state
- You would trade during “good sessions” even when in Drawdown state
- Result: taking trades when your edge is broken

**By combining both:**

- Performance State tells you: “I am aligned with market conditions” (hidden)
- Session tells you: “The market behavioral regime amplifies my edge” (observable)
- Together: “I have edge × this behavioral regime amplifies it = Expected PF 3.56”
- Result: Trade only when BOTH conditions align

This is what Shannon’s Information Theory calls **complementary information sources**. Two signals are maximally useful when they’re:

1. **Both informative** (each predicts outcomes)
2. **Conditionally independent** (one doesn’t make the other redundant)

Performance State and Session are exactly this.

#### State Persistence

There’s another benefit to using HMM states that the profit factor matrix doesn’t capture: the states identified in this analysis are highly persistent. Here’s the transition matrix:

![](images/8f6db667-4d75-4829-a649-07410e22ad98_934x249.png)

All states have 95%+ self-transition probability!

**What does this mean?**

Once in a state, the strategy is **likely to remain there**. This shifts focus on detecting which state you’re in, not predicting transitions. Once you know you’re in High Edge State, you can expect to stay there. So persistence is a proxy for confidence, which can inform position size.

This persistence is why trade-based HMM works for real-time trading decisions.

There’s a lot going on here, so let’s take a look at the strategy’s decision tree for clarity:

![](images/eb3c1063-29f0-4bec-9296-11b0f1e3c933_1898x5618.png)

## One Year Later: The Homunculus Lives

On Halloween 2024, I gave you a blueprint.

On Halloween 2025, I’m giving you proof of concept.

This is a system that knows when it has edge (performance states), recognizes when it’s in danger (loss states), and understands when THE MARKET amplifies or destroys that edge (session regimes).

The homunculus didn’t need more factors or better indicators or smarter optimization. It needed the ability to discover its own hidden structure through experience. It needed to trade, learn, and recognize patterns in its own performance that I never explicitly programmed.

That’s what the Baum-Welch algorithm does. That’s what Hidden Markov Models provide. That’s what trade-based HMM unlocks.

## Next: The Portfolio Awakens

Strategy 104 is a single strategy discovering its own hidden states.

The next evolution? **Portfolio-level state aggregation.**

Instead of each strategy operating independently, imagine a meta-system that:

- Monitors all active strategies’ performance states
- Detects when multiple strategies enter Drawdown State simultaneously
- Recognizes portfolio-level regime shifts before individual strategies do
- Allocates capital based on which strategies are in favorable state-session combinations

From individual consciousness to collective intelligence. From homunculus to civilization. I’ve talked about this before, but making it a reality is another thing altogether. Do you create one big meta strategy or do you change each strategy? Do you make the process chart based or can it run from the Strategy tab?

Hopefully I’ll figure it out before next Halloween.

As always, reach out with questions: AutomatedTradingStrategies@protonmail.com

We’re building something here. Something that might actually work long-term. The dual-layer architecture isn’t the holy grail yet, but it’s the closest we’ve come.

---

### Click [here](../../../downloads/gdrive/strategy104__1AOaP9N8HFOwKdYzjLEmAjslZGHiR8DsA/Strategy104.zip "source: https://drive.google.com/file/d/1AOaP9N8HFOwKdYzjLEmAjslZGHiR8DsA/view?usp=sharing") to download Strategy 104 (HMM Strategy #1) :

For NT8, download strategies to your desktop; keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On.

Select the downloaded file from your desktop.

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

---

*Celan Bryant | Automated Trading Strategies*
