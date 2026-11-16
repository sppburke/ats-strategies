---
title: NinjaTrader Updates You Should Know About
subtitle: Kraken money = NT on steroids
date: '2025-06-15'
updated: '2025-06-15'
url: https://automatedtradingstrategies.substack.com/p/ninjatrader-updates-you-should-know
slug: ninjatrader-updates-you-should-know
post_id: 166002044
type: newsletter
section: Newsletter
audience: everyone
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- ninjatrader
wordcount: 923
comments: 1
reactions: 5
description: Kraken money = NT on steroids
cover_image: images/eb1bb27b-ee9f-40e7-911f-1dd854e12bcb_909x451.webp
---

# NinjaTrader Updates You Should Know About

*Kraken money = NT on steroids*

> [Original post](https://automatedtradingstrategies.substack.com/p/ninjatrader-updates-you-should-know) · 2025-06-15 · Newsletter · free

---

*There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

I’m not just developing strategies—I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) first, then feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

Quick shoutout to all the fathers—whether you're teaching your kids about risk management, explaining why daddy works weird hours, or just trying to build a better future for your family through trading—Happy Father's Day! May your trades be green and your family time uninterrupted.

Let’s get into it…

***The 30-Second Summary***

- FVG Indicator = money printer finder (no more manual rectangles!)
- Time Highlighter
- Bug Fixes That Actually Matter
- Platform Upgrades That Don't Suck
- Everything faster = less lag, more profit
- The Kraken Era
- Prop firm strategy update
- More to come

---

As expected, Ninjatrader is finally making some major platform [updates](https://ninjatrader.com/support/helpguides/nt8/NT%20HelpGuide%20English.html?release_notes.htm). Between AI and the [Kraken buyout](https://ninjatrader.com/news/kraken-to-acquire-ninjatrader-introducing-the-next-era-of-professional-trading/), changes are coming in very quickly. These are the updates I want ATS readers to know about:

- **Fair Value Gap Indicator:** Finally, a built-in tool that spots price imbalances. Whether you call them FVGs, imbalances, liquidity voids, or inefficiencies— this indicator finds them all:

  - Green = gap up (bulls partying too hard)
  - Red = gap down (bears had too much coffee)
  - Auto-extends until filled

![](images/eb1bb27b-ee9f-40e7-911f-1dd854e12bcb_909x451.webp)

- **Time Highlighter:** Mark your power hours on the chart. Perfect for:

  - ETH trading windows
  - "I only trade the first 90 minutes" group
  - Avoiding that dead zone after lunch

![](images/3d2db734-4e84-4062-be66-286a2066a31d_909x451.webp)

- **New Error Handling For Automated Traders**:

  - Your strategy keeps running even when stuff breaks
  - No more 2 am wake-up calls
  - You still need to check your logs. Errors are logged, but won't disable your strategy
  - This is great for high frequency strategies (HWR) or strategies with a tight take profit or stop loss
- **Invert Your Charts**: This is what I call the fresh perspective hack. I’m in love with this feature. Flip any panel upside down. Because sometimes you need a different perspective (*or just want to mess with folk*)**.**

  ![](images/641e7129-8a00-448c-9f9f-37e47a40515e_909x451.webp)

  This feature is actually pretty useful for things like:

  - Comparing inverse ETFs
  - Analyzing currency pairs from different perspectives
  - Pattern recognition from a fresh angle
  - Making your losing trades look like winners (joke!)

**Bug Fixes That Actually Matter**

- ATM saves work properly—no more "why is my ATM acting weird?"
- Strategy Analyzer keeps your settings—stops resetting to 1-minute bars like a trader with OCD
- SuperDOM stacking works—pull/stack orders without the platform having a seizure
- IB connection stays alive—fewer "connection lost" heart attacks
- Trade Performance time filtering—analyze your winners without the lunch break disasters (I love this one!!!)

**Platform Upgrades That Don't Suck**

- Schwab is Live (Not Beta!)

  - Real trading now (if you have the add-on)
  - Hot lists for momentum traders
- Search for Indicators—Type what you want, find it instantly. No more scrolling through 200 indicators.

  ![](images/8e8299a1-0a3d-4b5d-8a12-4dfb1904229c_1320x1086.png)

**Looking Ahead (The Kraken Era)**

- In case you missed it, Kraken dropped $1.5 billion on NinjaTrader. What's coming:

  - Near Term:

    - Feature-parity mobile app (trade from the bathroom my friends)
    - Community plugin marketplace (buy that indicator your buddy swears by)
    - More frequent updates (*like I said, they now have Kraken money*)
- The Crypto Play:

  - Multi-asset platform: futures, forex, AND crypto in one place
  - On-chain flow overlays (see what the whales are doing)
  - 24/7 markets
- More money = faster development. That annoying bug you've lived with for 2 years? Probably getting fixed. That feature you've begged for? It actually might happen.

**Action Items (after you've recovered from Father's Day BBQs)...**

- Update to 8.1.5 (seriously, the drawing tools alone are worth it)
- Test the FVG indicator on your main timeframe
- Enable error handling for overnight strategies
- Start thinking about crypto integration for your strategies

There’s also word that NT might be getting into the prop firm game…more on that later in the week.

**Coming up…**

- End of quarter (Q2) review.
- Q3 portfolio reveal. Adding new strategies from the Incubator. I know I say this every quarter, but this is going to be the best quarter yet.
- Prop firm strategies update: T**he latest LLM models** (OpenAI03Pro and Claude Opus 4) so of course I had to ask them to create a strategy for the LLM Prop Firm Competition. These new strategies are definitely taking it to the next level. Both strategies have feature sets that are truly unique and I look forward to sharing them with you. You can read more about this ongoing project [here](../../ats-research/2025-05-03-using-ai-to-pass-funded-trader-evaluations/index.md). Here’s a quick update on forward test results from current LLM strategies after last week:

![](images/d676e7ad-f66e-4772-b4a8-10251c686d12_1119x241.png)

- Event study, now that we have AI, we can do a real event study on things like FOMC rate changes, Triple Witching, etc. We can even work backwards by conducting a cluster analysis using unsupervised ML techniques.
- [AI and Agentic Trading: Machine Learning Applications For Trading](../../podcast/2025-04-27-ai-and-agentic-trading-machine-learning/index.md) (Part 6) scheduled for end of June/early July.
- [Using Information Theory To Determine Bar Type & Frequency](../../ats-research/2025-06-01-using-information-theory-to-determine/index.md) (Part 2) scheduled for end of July/early August.

Skies the limit folks. So much is happening all around us. As dark as it is in some places, there’s so much to be grateful for. Make the time to hug those people you love and make this your best trading week yet.

Happy trading, and may all your FVGs fill in your favor.

If you have any questions/comments/suggestions, please send them along.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

💬 [1 comment](comments.md)
