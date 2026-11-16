---
title: Hidden States FOUND (Part 3)
subtitle: 'This HMM approach increased portfolio performance by 750% on out-of-sample-data. The Incubator went from losing $901K to making $5.8M. '
date: '2025-10-10'
updated: '2025-10-20'
url: https://automatedtradingstrategies.substack.com/p/hidden-states-found-part-3
slug: hidden-states-found-part-3
post_id: 170873879
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- HMM
wordcount: 1774
comments: 1
reactions: 6
description: This HMM approach increased portfolio performance by 750% on out-of-sample-data. The Incubator went from losing $901K to making $5.8M.
cover_image: images/a0c99e38-4649-4c2e-ac34-f6cd685a7527_704x704.png
---

# Hidden States FOUND (Part 3)

*This HMM approach increased portfolio performance by 750% on out-of-sample-data. The Incubator went from losing $901K to making $5.8M.*

> [Original post](https://automatedtradingstrategies.substack.com/p/hidden-states-found-part-3) · 2025-10-10 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

We’re not just developing strategies—we’re on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

There’s a pivot point in every successful journey where momentum fundamentally *shifts*. It’s the moment the hero stops running and starts chasing. It’s when Westley and Buttercup emerge from the Fire Swamp. It’s the instant Neo decides to rescue Morpheus, or when Jean Valjean returns to save Javert from the barricade. It’s when Atticus Finch stands guard at the jailhouse door or when Odysseus stops hiding his identity and strings his bow. It is the transition from a retrospective view of the challenges behind you to a prospective vision of the victory ahead.

Needless to say I am inspired. I’ve had an epiphany for our little experiment guys and it’s big. It’s bigger than the day I started forward testing. It’s bigger than the day I started tracking individual strategy performance (by variation). It’s bigger than the day I realized the holy grail was more process than strategy. And now that process, having gone through many iterations, is focused on finding the best strategy to use in the *current moment*. If you can do this at the portfolio level, well that IS the holy grail.

Currently, I select strategies based on a hybrid FIRE approach, which is retroactive. You can read more about the FIRE (Filter, Isolate, Refine, Expand) method [here](../../strategy-descriptions/2025-04-20-automated-trading-strategy-93-set/index.md), but it’s essentially a method that uses ML to create filters around certain conditional elements. It’s good to know, but rarely persistent enough to be reliable—like a map to a store that is constantly changing location. It’s good to know that the store is never open on Friday, but it would be even better to have a schedule or perhaps an alert system that tells you when the store is in your ***favorite*** location. You’ll also want to know:

- How long the store tends to stay at that location (state persistence)?
- If there’s any kind of order or sequence to the change in location (state sequence)?

I’m looking for an algorithm that finds the most profitable hidden, persistent locations. It takes all the trade data I have and not only tells me which strategies are best to trade, but when and how much.

### The Question That Started Everything

In [Part 1](../2025-08-06-from-codebreaking-to-market-mastery/index.md), I introduced Hidden Markov Models (HMM)—the mathematical framework behind Renaissance Technologies’ $66 billion success. In [Part 2](../../strategy-descriptions/2025-09-03-automated-trading-strategy-102-honne/index.md), we explored Chase Hughes’ behavioral psychology and how neurochemical states drive market participants.

Now comes the follow-up question: What is THE BEST way to ***use*** HMM and behavioral psychology in portfolio management?

The final answer was a surprise that came after falling into a deep rabbit hole. Questions surfaced like:

- What’s the difference between a state and a condition?
- What’s the difference between an observable and hidden state, and which is more persistent?
- Do we use HMM on price, or is it better to use HMM on actual trade data?

I won’t bore you with the rabbit hole details, but the end result was a new approach for strategy improvement and portfolio optimization. I’m talking about an approach that took the Incubator portfolio, a portfolio that lost $900K, and turned it into a **+750% improvement** (+$6.7M swing).

Enough already. Let’s get into it…

### The Shocking Discovery

<!-- paywall-break: everything below was behind the subscriber paywall -->

**March 6th, 2025, 1:51 AM** - **Strategy 3** enters a long position in NQ futures. The PFE indicator has turned bullish. Volume is thin—most of America is asleep. The trade runs cleanly for three hours and exits at 4:45 AM with a $1,720 profit.

The strategy logs this as trade #42 in what will eventually be a 611-trade dataset spanning February through September 2025.

Fourteen hours later, at 9:43 PM that same day, the exact same signal triggers. Same strategy. Same indicator reading. Same position size.

This time: -$6,195 loss.

Over the next seven months, this pattern repeats. 611 trades later the strategy is up over $150K, but the profit distribution is wildly non-uniform and highly risky.

Enter HMM analysis. I ran HMM on all 611 trades for Strategy 3.

**The finding:** Markets have hidden performance states that exist independently of time-of-day.

- **High Edge State**: Strategy’s logic aligns with market conditions
- **Neutral State**: Modest positive edge
- **Low Edge State**: Minimal edge
- **Drawdown State**: Strategy’s logic is NOT aligned with market conditions

Another key insight from the research: the states for Strategy 3 were highly persistent (95%+ probability of staying in same state), which means they are better for prediction.

Okay, so this worked for Strategy 3, but what about the entire portfolio?

When I then applied **Strategy 3 states** to **ALL** 252,165 (Feb-Oct 2025) trades from the now 336 different strategy variations running in the Incubator and merged them into ONE file (based on time of entry).

Training Set (66%): 166,428 trades

└─ Used to calculate profit factor matrix (not new states)

Test Set (34%): 85,737 trades

└─ Used to validate (out-of-sample)

I want to be clear—we’re not using Strategy 3’s specific state timeline, we’re using the thresholds obtained from the HMM analysis. In other words, we’re using Strategy 3’s ***thresholds*** for the entire portfolio. Think of it like using the same thermometer we made for one room on another room. The thresholds are the same, but the temperature (rolling profit calculations) are different.

So what happened?

**HMM states not only worked but STILL persisted at 90%+!!**

**Why the coherence? It’s hard to say, but it likely stems from common exposure:**

- Most trade futures (NQ, ES, RTY, etc.)
- All respond to market volatility
- All are affected by liquidity conditions
- All impacted by overnight gaps

Whatever the case, the implications here are huge *if this holds in testing* because it suggests that there may be a **PORTFOLIO-LEVEL regime that persists across ALL strategies simultaneously.** In other words, when the merged portfolio is in “High Edge”:

- It’s not random
- Most strategies are working well at the same time
- There’s a market condition favoring strategies

When the merged portfolio is in “Drawdown”:

- Most strategies are struggling simultaneously
- Market conditions are unfavorable
- Better to sit out EVERYTHING

This is as simple as a portfolio-level on/off switch which is much simpler than per-strategy tracking.

- High Edge state → Enable at 1x
- All other states → Skip

Here’s a breakdown of how each state performed under this logic:

![](images/3300b195-bba8-4b90-bb99-e9c95facdb0c_948x331.png)

So even without any position sizing, you get a 238% bump by just trading in the High Edge state.

What if we supersize by 3x during high edge?

- High Edge state → Enable all strategies using 3x original contract size
- All other states → Skip

**+750% improvement** (+$6.7M swing). This comes from HMM with position sizing 3x in High Edge states.

And that’s just over the test period.

Of course, it really gets interesting when you think about the possibility for a two-layer approach that ***also*** incorporates strategy specific states. For example:

- Layer 1 (Portfolio): Is the market good for my strategies in general?

  - → High Edge portfolio: Proceed to Layer 2
  - → Drawdown portfolio: Turn everything off
- Layer 2 (Strategy): Which **specific** strategies are in High Edge?

  - → Enable those only
- Position sizing:

  - Portfolio High Edge + Strategy High Edge = 3x
  - Portfolio High Edge + Strategy Neutral = 1x
  - Portfolio Neutral + Strategy High Edge = 1x
  - Portfolio Drawdown + anything = 0x

And what happens when I actually **develop thresholds based on portfolio data** rather than Strategy 3 data?

No matter what, I think we can only improve edge from here.

### Conclusion: HMM Is More Persistent (and Therefore More Predictable) Than FIRE

I love the FIRE method. I created it, so it’s hard to pick it apart, but I believe the HMM approach will be more robust over time for several reasons:

- **Structure vs. Outcomes:** FIRE uses historical patterns (consecutive wins/losses, time filters, MAE percentiles) as predictive rules. These are outcomes from a specific sample period, not metrics based on underlying market structure.
- **Degradation Over Time:** FIRE parameters degrade immediately because they’re fit to historical sequences.
- **Real-Time Adaptation:** While FIRE requires constant re-optimization, HMM adapts naturally.
- **FIRE Ignores The Why:** “Skip after 3 losses” and “triple after 2 wins” are rules without causality. Why do they work? You don’t know—you just observed them in 193 trades, which is fine, but knowing why adds to persistence. **HMM reveals WHY**: High Edge State works because deadline pressure + institutional conviction = follow-through. This **causal story is more robust** than “because it worked in the sample.” When market structure changes, you’ll know if your HMM edge persists (are states still stable? Is the profit factor matrix still valid?). With FIRE, you’ll just see degradation without understanding why.
- **HMM Framework is Period-agnostic:** because it detects states from current performance, not historical patterns. You can run it on any period and it will find the states relevant to that period.

As much as I like the FIRE approach, I think it’s time for some electricity. HMM is **detecting underlying performance regimes** which is more likely to persist. If this is real; that is, if this performance holds through forward testing, it’s the biggest breakthrough we’ve ever had.

I will admit, these results look too good to be true and they may very well be. I’ll be testing the process over the next month or so. If the results hold, I think it’s safe to say we’ve reached that point in the story when things begin to really pivot.

I can see victory ahead.

If all goes well, I’ll be using this approach to inform the weekly alert system so look for updates on this methodology in that space.

Alerts for the upcoming week will be published on Sunday.

This is an evolving process, so please let me know if you have any questions/concerns/comments. [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

💬 [1 comment](comments.md)
