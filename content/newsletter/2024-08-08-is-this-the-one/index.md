---
title: 'Is This The One? '
subtitle: This strategy placed an asymmetric “bullish bias” on a reversion to the mean strategy and made $37K in the last 5 weeks.
date: '2024-08-08'
updated: '2024-08-08'
url: https://automatedtradingstrategies.substack.com/p/is-this-the-one
slug: is-this-the-one
post_id: 147307455
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Strategy 40_rev
- Strategy 40 reverse
- Strategy 40
strategies:
- 40_rev
wordcount: 1612
comments: 0
reactions: 1
description: This strategy placed an asymmetric “bullish bias” on a reversion to the mean strategy and made $37K in the last 5 weeks.
cover_image: images/f0702930-81db-49f3-88be-4912b85318c0_1024x1024.webp
downloads:
- file: downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER LICENSE AGREEMENT (EULA) .pdf
  source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing
- file: downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/Strategy40rev.zip
  source: https://drive.google.com/file/d/1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/view?usp=sharing
---

# Is This The One? 

*This strategy placed an asymmetric “bullish bias” on a reversion to the mean strategy and made $37K in the last 5 weeks.*

> [Original post](https://automatedtradingstrategies.substack.com/p/is-this-the-one) · 2024-08-08 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. If you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. **The best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This material is for educational purposes only and should not be viewed as investment advice.*

---

**[FAQs](../2022-05-26-frequently-asked-questions/index.md)**

---

![](images/f0702930-81db-49f3-88be-4912b85318c0_1024x1024.webp)

As promised in the last Mudder Report and forward test update, I wanted to provide a quick overview of what’s going on with Strategy 40. Let’s get right to it.

As of 8/6, **Strategy 40’s inverse (Strategy 40_rev) is the highest performing strategy by net profit in the entire Q3 forward test portfolio**, which consists of approximately 145 different strategy variations.

**[Q3 Forward Test Portfolio](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

The Q3 forward test is a forward test that started at the beginning of July. It uses live data on simulated accounts. By running the strategy live on simulated accounts, we’re able to get a cleaner understanding for how a strategy performs without having to worry about the myriad issues backtests often create. Case in point, the backtest told us that Strategy 40 was great; it turned out to be the worst.

If anything, this post is a case study in the *importance* of the forward test. Not only did we save ourselves the misery of a huge loss, we also found a strategy that may perform well in all markets, even highly volatile markets like the one we’re experiencing today.

**[How To Create A Forward Test](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md)**

As a quick background, in the Q1 and Q2 Forward Test, Strategy 40 was **one of the worst performing strategies** in the portfolio. Instead of scrapping the strategy, I reversed it. As I’ve mentioned before, this is another way to pull value out of forward tests. It’s important to note that this can’t be done with all strategies, i.e., strategies with rigorous risk management systems.

I’ve been forward testing Strategy 40_rev on live data since the beginning of July. These are the performance results:

![](images/2e41507c-c44a-4cda-844b-5ac44529a9ae_3819x1766.png)

Strategy 40_rev has a 4.20 profit factor with 11 trades. Keep in mind, this is over one of the most volatile periods the market has seen in the last two years. We’ve got a 63% win rate and a max drawdown of $6K on a total net profit of $37K.

Here’s a tabular view of all trades:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/f0fa2d1c-d08f-4ab8-be48-a3f0c81575d6_3794x1826.png)

And this is the breakdown by hour of day based on **entry** time:

![](images/52d31489-c097-478d-aadb-ba9ba15de648_3804x1817.png)

### How Did I Determine Parameters?

Another interesting fact about this strategy is that it does not use the original parameter set. There are four parameters, which can be time consuming to optimize on, but that’s where NT’s [genetic algorithm](https://ninjatrader.com/support/helpguides/nt8/NT%20HelpGuide%20English.html?ai-generate.htm) comes in.

Instead of searching through all possible combinations, the genetic model narrows the field based on a selection process that mirrors *at least one* process of evolution to find **the fittest.**

It starts with a randomly generated population, which you input. It then calculates the fitness of each solution. It then selects the fittest solutions to be parents. Those parents are then combined to produce offspring — this action is defined by the “crossover rate” in the model. Of course the only way to truly mimic nature is to add mutation, which you can also change in the model. The algo then replaces the old population with the new one, which you can adjust with the “Reset” value. The entire process continues for a maximum number of iterations or “Generations”.

This is actually quite an impressive tool. It took a while to get the settings right, but I think it was worth the effort. Here’s a screen shot of the settings I use when using the genetic model in the optimizer:

![](images/9ff8f22b-bcb8-47d5-9008-eac216ef2978_612x812.png)

It’s important to note that I use a different set of parameters when using [AI Generate](https://ninjatrader.com/support/helpguides/nt8/NT%20HelpGuide%20English.html?ai-generate.htm) (NT’s generative AI tool).

The goal with genetic algos is to mimic the principles of nature to find a solution set to a *vast* solution space and then converge on “high-quality” outcomes, which in my case is “high profit factor” strategies. This is why I used the genetic algo for Strategy 40.

If I’m honest, however, the forward test does not bode well for the genetic algo, because I found the parameters I’m using for Strategy 40 with the genetic algo, which led to one of the worst performing strategies in the Q1 & Q2 forward test. It was only when I reversed it that it went from the worst to the best.

So the genetic model helped to find these parameters, but the jury’s still out on its effectiveness as a tool. It’s worth noting that out of the 44 strategies in the Q3 Forward Test with net profit higher than $1K, five variations were running parameters found by using the genetic model in the NT8 Optimizer.

### Strategy Structure & Key Attributes

I want to take a minute to analyze Strategy 40_rev’s structure. I think it’s a great example of how you can use forward test results to ***create*** strategies. What’s interesting is that Strategy 40 is a lot like Strategy 44, another ATS top performer that I’ll be reviewing shortly. They both have a similar structure that is worth exploring more. First, let’s take a look at the original Strategy 40.

**Enter Long:**

- When MACD Average is greater than 12
- When MACD crosses below MACD average

**Exit Long:**

- **When MACD crosses above 2**

**Enter Short:**

- When MACD Average is less than -18
- When MACD crosses above MACD average

**Exit Short:**

- **When MACD crosses below -2**

The basic premise is that we’re on the hunt for extremes above MACD 12 and below MACD -18.

![](images/acfa9b23-6984-4b5c-83cd-be24b592bc7e_1169x763.webp)

So the strategy goes long above MACD 12 and short for an MACD below -18.

If we reverse it, it looks more like a reversion to the mean strategy.

#### Strategy 40_rev is:

**Enter Long:**

- When MACD Average is less than 12
- When MACD crosses above MACD average

**Exit Long:**

- **When MACD crosses below 2**

**Enter Short:**

- When MACD Average is greater than -18
- When MACD crosses below MACD average

**Exit Short:**

- **When MACD crosses above -2**

#### And this is the strategy if we use the parameters found by the genetic algo:

**Enter Long:**

- When MACD Average is less than -**43** (MACD Minimum variable)
- When MACD crosses above MACD average

**Exit Long:**

- When MACD crosses below **20** (Exit Long Variable)

**Enter Short:**

- When MACD Average is greater than **42** (MACD Maximum variable)
- When MACD crosses below MACD average

**Exit Short:**

- When MACD crosses above **1** (Exit Short Variable)

This is on an **84 minute chart**.

### What’s going on: How did the strategy change?

![a group of red arrows on a black surface](images/photo-1636013912260-a176d5e08408-ebff8f8012.jpg)

*Photo by 愚木混株 cdd20 on [Unsplash](https://unsplash.com)*

Instead of entering a long when the MACD is trending up in the extreme or a short when the MACD is trending down in the extreme—as you would in a continuation or breakout strategy—Strategy 40rev enters a long when the MACD is trending down or has hit a lower threshold. Likewise, it enters a short when the MACD is trending up or hits a higher threshold. Ultimately, the success of the strategy is dependent on **reversion to the mean**.

The change in parameter settings provided by the genetic model increases the extent of these extremes. So the strategy enters fewer trades or is more “conservative” than the original, but wider thresholds make way for the capture of larger moves. There’s also a kind of asymmetric “bullish bias” in the trade alignment so the parameters are *more tolerant* of long positions (exits at MACD 20) compared to short positions (exiting at MACD 1). Even **with** that bullish bias, the strategy has performed well over the last five weeks, which have been largely bearish. It makes me wonder if we’ve found the foundation of a “holy grail” worthy strategy.

These are the tabs in the Strategy Builder:

![](images/d1073cb1-c5f5-4fb5-844e-4fb737f21b59_1644x1608.png)

![](images/cb0c202c-1e7d-42ef-971a-cd80061f2462_1640x1596.png)

![](images/837ef0f5-f067-47d9-8f06-62182b8e8bbe_1638x1598.png)

![](images/527b3476-8735-4e51-9756-630f23609572_1652x1598.png)

*Strategy 40_reverse*

### Next Steps and Future Research

I think Strategy 40_rev’s strength or key attribute is that it makes use of extremes to find entry points *and* reversion to the mean to find exits. A v2 or in this case v3, might be additional MACD maximums and minimums tied to signal strength. The further away the maximums or minimums are from 0, the higher the contract size. I’d also like to add other instruments to the forward test for Q4, and perhaps add a filter for changing market regimes: up, down, and sideways.

Look for an update on the Q3 Forward Test by end of week. So far, there are 44 strategies with a net profit higher than $1K over the last 5 weeks. I’ll be providing a breakdown of profit factor as well as net profit in this update.

The hunt continues…

Please let me know if you have any question/comments/suggestions.

Contact: AutomatedTradingStrategies@protonmail.com

---

### Download Strategy 40_rev for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the [end user agreement](../../../downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER%20LICENSE%20AGREEMENT%20%28EULA%29%20.pdf "source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing").

### Click [here](../../../downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/Strategy40rev.zip "source: https://drive.google.com/file/d/1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/view?usp=sharing") to download Strategy 40_rev

Download the Strategy to your desktop, keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On

Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
