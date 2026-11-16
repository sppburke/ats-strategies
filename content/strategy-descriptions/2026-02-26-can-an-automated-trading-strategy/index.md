---
title: 'Automated Trading Strategy 3 Enhanced: Can An Automated Trading Strategy Teach You How To Trade? '
subtitle: 'The strategy that talks back: Strategy3 Enhanced'
date: '2026-02-26'
updated: '2026-04-14'
url: https://automatedtradingstrategies.substack.com/p/can-an-automated-trading-strategy
slug: can-an-automated-trading-strategy
post_id: 185437211
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Automated Trading Strategies
strategies:
- '3'
wordcount: 2361
comments: 0
reactions: 5
description: 'The strategy that talks back: Strategy3_Enhanced'
cover_image: images/42e51477-ccb0-4888-a401-54976fd108a5_1781x1129.png
downloads:
- file: downloads/gdrive/strategy3-enhanced-licn__1Fc8IolJceR9ldQcxNyelazvjOFcYbvBG/Strategy3_Enhanced_LICN.zip
  source: https://drive.google.com/file/d/1Fc8IolJceR9ldQcxNyelazvjOFcYbvBG/view?usp=sharing
---

# Automated Trading Strategy 3 Enhanced: Can An Automated Trading Strategy Teach You How To Trade? 

*The strategy that talks back: Strategy3 Enhanced*

> [Original post](https://automatedtradingstrategies.substack.com/p/can-an-automated-trading-strategy) · 2026-02-26 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../2021-08-06-strategy-descriptions/index.md)**

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

I remember what it was like to be a new trader. The last thing you need is more raw statistics. Nobody wants to hear that the current bar range is 1.47 times the 14-period ATR. That’s just noise. It’s the adults talking in a Charlie Brown cartoon—wah wah wah wah wah. What you actually need is context and reference. You need to know that volatility is expanding and price is moving with force. That is exactly what the plain-English overlay in Strategy 3 Enhanced tells you.

#### Strategy 3

Strategy 3 was originally published on January 14, 2021. You can view the original [here](../2021-01-14-automated-trading-strategy-3/index.md). It is still one of my favorite strategies. The edge is proven, which is why it’s in the Q1 2026 Forward Test. Here’s the current performance from January 4th through February 26th of this year:

![](images/10d2d11d-e932-4d12-aa66-4bd1abf7439a_3234x1607.png)

*Strategy 3 on 1 NQ contract*

Here’s the equity curve:

![](images/a381c1e4-191b-4431-95bc-c293bceac2f6_3799x1282.png)

You could argue that Strategy 3 needs no enhancement, but since we have the data, why not refine it and add **visual feedback**. Strategy 3 Enhanced visuals are, in my opinion, worth as much as the edge itself.

This is a tool I’ve been working on with some of you for a year now. The numbers are solid, but the real work was building the visual layer that makes those numbers helpful in real time.

The first problem is that the session direction rules had to come from forward test data, not intuition. You cannot just decide that the European session favors shorts. You have to have the data to prove it, which means running the raw strategy long enough (I used one yr of forward test data) to generate a statistically meaningful sample by session and direction before you can build the filter. Most people never get that far because they optimize on backtests instead.

The second problem is the dual-channel visual design. Bar body encodes direction. Bar outline encodes regime. Those are two independent information streams on the same candle and they cannot conflict or confuse each other. Getting that layering right without making the chart unreadable took real iteration.

The third and hardest problem is the status overlay. Mapping every possible combination of session, regime, position state, daily PnL, and win streak into plain English sentences that are accurate in every scenario is genuinely difficult. It is not just display logic. Every state transition has to produce a sentence that is true, useful, and readable in real time.

But the core tension goes back to awareness.

A manual trader reads the chart before the trade. They look at the session, what volatility is doing, the trend structure, and then they decide. The context comes first. The trade comes second.

An automated strategy does the opposite. It detects a signal and fires. The chart is just a display of what already happened. There is no pre-trade reading, no awareness of where you are in the session, no feel for whether the move has conviction behind it. It is just: condition met, order sent.

What made Strategy 3 Enhanced hard to build is that we were trying to give an automated strategy the thing that manual traders have naturally, which is contextual awareness before the entry. The session matrix, the regime layer, and the status overlay are being read by the chart before it trades. That is not how automated strategies are typically designed.

And the visual system closes the loop in the other direction as well. Now a manual trader can watch Strategy 3 Enhanced run and learn what the strategy sees before it enters. In this way, the chart teaches the chart reader. The automated strategy is doing the reading for you and showing its work in plain English, which is something a manual chart reader can study and internalize over time.

So Strategy 3 Enhanced is both an automated trading strategy ***as well as*** a manual tool to help increase awareness of regimes and state changes in the market. It takes the utility of automated trading one step further by also helping traders to visualize how Strategy 3 responds to different markets.

#### Chart Talk

Trading charts are mute. They show you price; they show you indicators, but they do not explain what is happening or why your strategy is doing what it is doing. You have to decode that yourself, in real time, under pressure, while the market is moving.

Strategy 3 Enhanced is a self-documenting chart. It provides an overlay for each session/regime. For example, as I write this, here is what the overlay says right now, live, in plain English:

> *Evening session. No trades are allowed. Strategy is flat. Volatility is normal. No unusual market condition detected. No position is open. Waiting for a signal.*

That is not a tooltip. That is not a help menu. That is a five-line narrative that updates on every bar, describing exactly what the system sees and why it is behaving the way it is. A trader who has never seen this strategy before can sit down, look at the chart, and understand the situation in under ten seconds.

**This matters because the moments when you most need clarity are precisely the moments when you are least likely to have it.**

The mockup below shows all seven sessions left to right with each regime type labeled. We’re going to look at what an actual NQ chart looks like in a moment, but I wanted to show you this mock up first because it’s a little easier to digest.

![](images/fa612ea0-3bec-42ea-9818-0c21c1b2f4c9_1864x693.png)

Every layer answers a question you would otherwise be asking yourself under stress:

- “Why isn’t it trading?” → overlay tells you
- “Should I override this?” → the PF numbers are right there
- “Is this a bad time to be in?” → vol ratio, session color
- “How hot is the streak?” → streak counter

The visual system encodes three independent signals at the same time to do this:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- **Session background** is the broadest layer. Seven distinct sessions, each with its own color: overnight blue, European purple, US Open green, Morning teal, Afternoon steel, US Close gold, Evening red. The color itself tells you the trading context. Red means the Evening session is active and no trades are allowed at all. Gold means the US Close session, shorts only. Steel means Afternoon, longs only. You do not look this up. The chart tells you.
- **Bar body** is the direction layer. Green means PFE is rising, momentum is bullish. Red means PFE is falling, bearish. Gray means the session has blocked trading entirely. At a glance, every bar communicates directional bias. This layer never turns off, which means you always know what the momentum engine is reading, even when no trade is possible.
- **Bar outline** is the regime layer. This is where it gets interesting.

The outline answers a question the body cannot: not just which direction, but what kind of move this is.

- Amber outline means volatility is expanding. The current bar’s range is meaningfully larger than the recent ATR average. Price is moving with genuine force.
- Yellow outline means stop cascade warning. The prior bar was a large spike and the current bar is retracing into it. The move may already be over.
- Teal outline means trend compression. PFE is strong but the bar range is contained. Institutional accumulation pattern, quiet and steady.
- Violet outline means thin air run. Price moved hard but volume was not there to support it. The displacement is fragile.

When the outline matches the body color, conditions are normal. No special regime is present.

#### Amber Is Not a Caution Signal

This is the most important thing in this entire post.

When I first tested this with new traders, a few of them interpreted volatility expansion (amber) as a warning. Expanding volatility, they thought. Be careful.

That is backwards.

Amber is a confirmation signal. It is the highest confidence condition the system can show you. When you have a steel afternoon background (longs only), a green body (PFE rising), and an amber outline (volatility expanding with genuine force), all three dimensions of the system are in agreement. The session allows the trade. The momentum engine is pointing in the right direction. The market is moving with **real energy behind it**.

That combination says: hold your position and do not flinch. Here’s an example of an actual chart:

![](images/42e51477-ccb0-4888-a401-54976fd108a5_1781x1129.png)

The February 12 through 23 window in the chart captures several teachable situations.

- On February 12, there was a sharp opening drop. Evening session, red background, gray bodies, “Exp Vol” labels on the bars below them. Volatility was expanding in a blocked session. The system did not trade. A discretionary trader watching price drop might have felt the urge to short. The system did not feel anything. It just followed its rules.
- The second callout shows the Morning session, where both longs and shorts are allowed. Green body, amber outline, Exp Vol label on the bar. The same combination you see in the Afternoon callout, but in a different session with different rules. This is the point: the body and outline tell you what momentum is doing and how much force is behind it. The background tells you what the session permits. You need all three layers together before you have the full picture. Amber without the right session context is not a trade signal. Amber inside a permitted session with a matching body color **is.**
- February 15 had a textbook clean short in the US Close session. Gold background, red bodies, no warning outlines. No unusual regime present. Just session permission, bearish momentum, and normal conditions. That is the cleanest signal type the system produces.
- February 18 was the amber rally. Steel Afternoon background, green bodies, amber outlines stacked. The system held long through the entire move because every bar was confirming.
- February 19 showed an Evening session transition at a price reversal point. Blocked labels appeared immediately. The system prevented a noisy counter-trend entry at exactly the right moment.
- February 22 and 23 showed thin air characteristics on some of the upward moves. Green bodies (bullish momentum) with violet outlines (low-volume displacement). Direction was right but the signal was fragile. Tighter management was appropriate.

Now let’s talk a bit more about what Strategy 3 actually does.

#### Strategy 3 Enhanced: PFE Momentum Gets Context

Strategy 3 has been in the ATS catalog for a while. The signal is simple: PFE rising, enter long. PFE falling, enter short. Good bones. The problem is it had no context. It would fire at 2am, 10am, and 3pm and treat them identically. Same rules, no filter. That led to huge drawdowns.

When I cut the forward test by session and direction, the profit factor spread was enormous. Some session/direction combinations were near 5.0. Others were below 1.0. The signal was right. The timing was not.

So what does Strategy 3 Enhanced do differently?

Every bar maps to one of seven sessions, each with a directional rule derived from forward test data:

- Overnight (02:00–04:00): Long only
- European (04:00–08:30): Short only
- US Open (08:30–10:00): Long + Short
- Morning (10:00–12:00): Long + Short
- Afternoon (12:00–14:00): Long only
- US Close (14:00–16:00): Short only
- Evening (18:00–02:00): Blocked

These rules are not arbitrary. European longs were a consistent drag. Afternoon shorts were losing edge. Evening was noise. The matrix is the data speaking. The session filter is the structural layer. The behavioral layer is the win streak pause. After three consecutive wins, the strategy stops entering new positions. The overlay flags it: “PAUSED: 3 consecutive wins. Mean reversion risk is elevated.”

This is behavioral. Long win streaks produce overconfidence in live execution. The pause lives in the code rather than depending on discipline in the moment.

All of this is great, but does it get results?

#### Results

The session direction filter alone moved the raw PFE signal to a profit factor around 2.0 on the forward test subset withheld from training. Adding the volatility soft filter at 1.3x produced: 42 trades, 64.3% win rate, and a PF of 4.47. One forward test period is not proof. It is a strong hypothesis that goes into the Incubator.

Look for Strategies 4 & 5 Enhanced in the coming weeks. Strategy 4 was shelved, but I will be bringing it back for this debut.

Questions? Reply to this post or reach out directly. **Automated Trading Strategies** [automatedtradingstrategies.substack.com](../../README.md)

---

### Download

**Strategy 3 Enhanced** is available to paid subscribers.

📥 **[DOWNLOAD STRATEGY 3 ENHANCED](../../../downloads/gdrive/strategy3-enhanced-licn__1Fc8IolJceR9ldQcxNyelazvjOFcYbvBG/Strategy3_Enhanced_LICN.zip "source: https://drive.google.com/file/d/1Fc8IolJceR9ldQcxNyelazvjOFcYbvBG/view?usp=sharing")**

### Installation Instructions

1. Click on the link above to download the file.
2. Download the Strategy to your desktop, keep it in the compressed .zip file.
3. From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On
4. Select the downloaded file from your desktop

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

Coming soon:

- APM, Live Test and Forward Test Update
- Strategy Alerts For March 1 - 6
- Post: How To Select The Best Strategies To Trade For The Day
- Post: Strategy 108: The Ice Fishing Strategy
- Post: Awareness Exercises For Traders
