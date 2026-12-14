---
title: 'ATS Selection Models: What the Best Models Have in Common '
subtitle: Of the Seven Models I Highlighted Last Time, Two Are Still on the Board, and One Made $162,735 in Four Weeks
date: '2026-11-22'
updated: '2026-11-22'
url: https://automatedtradingstrategies.substack.com/p/ats-selection-models-what-the-best
slug: ats-selection-models-what-the-best
post_id: 225951542
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- Selection models
- Intermittant Portfolio
- Wave 4
- APMs
wordcount: 1102
comments: 0
reactions: 4
description: A3 Made $170,700 in Three Weeks by Passing Over the Leaders and Picking the Quietest Winners in the Forward Test
cover_image: images/5918996d-5f88-4a45-93aa-d3c6ca6d7e5f_1089x824.png
---

# ATS Selection Models: What the Best Models Have in Common 

*Of the Seven Models I Highlighted Last Time, Two Are Still on the Board, and One Made $162,735 in Four Weeks*

> [Original post](https://automatedtradingstrategies.substack.com/p/ats-selection-models-what-the-best) · 2026-11-22 · Strategy Descriptions · paid subscribers

![](images/4b4b8aec-5502-4005-a1f9-7c10a45f4fac_1021x434.png)

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

**[For Charts of Top Performers Click Here](https://atsforwardtest.com)**

---

> “The essence of strategy is choosing what not to do.”
>
> Michael Porter, “*[What Is Strategy](https://hbr.org/1996/11/what-is-strategy)*?” (Harvard Business Review, 1996)

This week I want to follow up on something we talked about a few weeks ago: [strategy selection models](../2026-10-25-ats-selection-models-out-of-209-strategies/index.md). These models are not a part of Wave 4, but they will be an integral part of Wave 5. Wave 5 is set to start on January 10, 2027.

Wave 1 started testing Automated Portfolio Managers (APMs) on a static portfolio of the best forward tested strategies. Now that we have a better toolset, the goal is a forward test that is more fluid, made possible by a selection model that chooses the best strategies to trade for that day or week, and an automated portfolio manager (APM) that helps to bring even more context to the entry decision. The selection changes as the results come in, and it is updated every hour, which makes learning faster by removing the only human still in the loop.

The market is constantly evolving. Every trader, every fund and now every AI agent is studying the same prices, and every edge they find changes the thing they are studying. By the time a pattern is obvious, the market has already found a new path to walk. So edge shows up, but it shows up in patches based on the market that’s best for that strategy. A strategy prints for three weeks, bleeds for two, then prints again. I believe there’s also something about agentic activity that is creating a faster discovery process. Patterns and anomalies are found quicker. Regimes change faster.

I use strategies as a substrate, a way to know what kind of market it is, and for the first time we have 250+ strategies to read it with, some of which have been running in a forward test since July.

The question a selection model answers is this: **Out of more than 250 strategies, which ones do you run next week?**

It answers with a fixed rule. Every Friday after the market closes, it reads the whole forward test and picks a handful of strategies for the week ahead. Go to [atsforwardtest.com/members](https://atsforwardtest.com/members) and open the Selection Models (Experiments) tab. Picks appear there by about 4:47 p.m. Central every Friday, and paid subscribers see every pick by name.

#### How The Models Selected on October 25 Are Doing Now

On [October 25 I highlighted seven models](../2026-10-25-ats-selection-models-out-of-209-strategies/index.md). V3.6, V2.8 and V3.8 were there because they had never had a red week. A5 was there for its win rate. A1, A2 and A3 were there because they made the most money.

Since then, every model has made four weeks of picks ahead of time. Here is how the seven have done:

![](images/5918996d-5f88-4a45-93aa-d3c6ca6d7e5f_1089x824.png)

Together the seven made $127,425, and A3 made more than all of it. The three models that had never had a red week *all* lost money.

Across the whole board, 10 of 29 model lines made money on sealed weeks. Today, the top three models are A3 at $162,735, A4 at $60,821 and A2 at $9,595. A2 is A3 without the E-mini S&P and Dow, and 9 of their 12 sealed picks were the same strategies. That overlap is why the next step is making sure the picks are **uncorrelated**.

A selection model decides once a week which strategies run. An APM watches those strategies trade and decides, trade by trade, which ones to take and which to skip. So the game comes down to this: select the best strategies, uncorrelated, both trending and mean reverting, and then place an APM on top as a harness. The different types of strategies give the APMs the ability to select the best trades, the opportunity to do what they’re good at.

I feel like we’re getting closer, but the beast we’re hunting has use of the same tools. The same AI that let me test more ideas this year is doing the same for everyone else in the market. If the beast has the same tools, you don’t win by finding one edge and holding it. You win by getting ahead of edge moves, which is what an hourly selection model is for.

#### What A3 and A4 Do Differently

So what do the top two models do? You might be thinking they take the strategies with the most profit, which is a good guess, but they do close to the opposite.

<!-- paywall-break: everything below was behind the subscriber paywall -->

A3 looks at every strategy in the forward test, **not only the Front Page**. It removes any strategy that has run fewer than 20 days. It removes any strategy that has won fewer than half its weeks. Of the steady winners that are left, it takes the 3 with the smallest average week.

The logic is simple: a strategy that wins most of its weeks and has not had a big week yet is cheap. A3 buys it before the big week shows up in the numbers.

A4 runs the same steps with two changes. It requires at least four weeks of record, and it takes the 6 steady winners with the lowest profit factor. Both models look at everything, value steady over big, pass *over* the leaders, and keep the Selected Book small.

It is not a smooth ride. A3 made $158,775 the week ending October 30, gave back $28,790 the next week, made $40,715 the week after that, and lost $7,965 last week. A4’s worst week is a loss of $8,840.

#### Model Cull

On Friday, November 20, I made the first cut. The rule is simple: a model whose sealed weeks add up to a loss leaves the board. There were 29 weekly model lines on the board. Ten are left.

V4.1 and ND1 left under the board’s standing rule, which drops a model whose average net per pick falls below zero. V4.1 is worth a mention. It was green in each of its first three sealed weeks, up $27,592, and then lost $55,002 in the fourth.

Here’s a look at every model and the rule it runs. A line through a model means it has been cut.

![Every selection model and the rule it runs; a line through a model means it has left the board](images/8e199572-134e-4d10-ad22-5ec858378d80_1400x1636.jpg)

And here’s the board after the cut. The Forward Only column counts sealed weeks alone.

![The weekly scoreboard after the cut](images/5b1a21b8-95ad-4b86-82ce-f3f8731af0e9_1400x680.jpg)

#### Final Thoughts

The next sealed week is the week ending November 27.

To find any of these models, go to [atsforwardtest.com/members](https://atsforwardtest.com/members) and open the Selection Models (Experiments) tab. Picks appear there by about 4:47 p.m. Central every Friday, and paid subscribers see every pick by name.

Happy Thanksgiving, and trade well!

If you have any questions, comments or concerns, please contact me here: Celan at AutomatedTradingStrategies@protonmail.com.
