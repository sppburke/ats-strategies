---
title: 'LLM Trading Strategies Update: Plus a Prop Firm Plot Twist (Part 5)'
subtitle: My Prop Firm Journey Takes a Turn
date: '2025-07-09'
updated: '2025-07-09'
url: https://automatedtradingstrategies.substack.com/p/llm-trading-strategies-update-plus
slug: llm-trading-strategies-update-plus
post_id: 167727174
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- prop firms
wordcount: 1455
comments: 4
reactions: 4
description: 'Plus: Prop Firm Update, TopStep Has Forsaken Us, LLM Strategy Performance Update, & Automated Strategy #100.'
cover_image: images/248d9e79-de9b-4077-bb13-b3cd53180980_3142x962.png
downloads:
- file: downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/AI Created Strategies (Grok, Manus, OpenAI3,4).zip
  source: https://drive.google.com/file/d/1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/view?usp=sharing
- file: downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/Claude.zip
  source: https://drive.google.com/file/d/1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/view?usp=sharing
- file: downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/Strategy 101.zip
  source: https://drive.google.com/file/d/1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/view?usp=sharing
- file: downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/Strategy100.zip
  source: https://drive.google.com/file/d/1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/view?usp=sharing
- file: downloads/gdrive/futures-prop-firms-table__1IfZqqDmi36cdo-08wd56SIp8jFYmbyRT/futures-prop-firms-table.html
  source: https://drive.google.com/file/d/1IfZqqDmi36cdo-08wd56SIp8jFYmbyRT/view?usp=sharing
---

# LLM Trading Strategies Update: Plus a Prop Firm Plot Twist (Part 5)

*My Prop Firm Journey Takes a Turn*

> [Original post](https://automatedtradingstrategies.substack.com/p/llm-trading-strategies-update-plus) · 2025-07-09 · Newsletter · paid subscribers

***Important:** Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

I’m not just developing strategies—I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) first, then feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

This is a follow up to a post I wrote a few weeks ago titled *[The Prop Firm Paradox: Win Too Much, You Lose](../2025-06-17-the-prop-firm-paradox-win-too-much/index.md)*. It was a post warning you about the consistency rule that Topstep has for the funded trader evaluation and how to avoid getting an increase in your overall profit target—something I was unable to do. Thankfully, I *was* able to clear the new target set, but I learned a few things in the process I want to share with you.

First, as a quick recap, this is Part 5 in a series about using LLMs to create automated strategies to pass prop firm evaluations. I selected Topstep based on three primary features:

1. they have a good reputation for reliable payouts,
2. they welcome automated trading; and,
3. they have an ‘end of day’ rather than an intra-day trailing stop.

These were critical in the determination and Topstep won.

Fast forward, I’m two months into this thing and Topstep announces that it’s only funding traders that use TopstepX, its own platform. Here’s an excerpt from the site:

![](images/72cd7181-4242-4950-b4ff-c49d4f44e904_1010x434.png)

*[Important Changes To Topstep Supported Platforms](https://help.topstep.com/en/articles/8284138-list-of-supported-platforms)*

I won’t bore you with my initial reaction, my initial, my initial reaction, my initial reaction—as you can see, I’m still a bit stuck. Needless to say I was not happy, but it is what it is. So we’ll have to abandon Topstep ISO a new Prop firm.

Meanwhile, I’ll give you a quick update on where I am/was in the process. The first account was $50K; it passed with no issues. So I decided to try for three $150K account.

Account #1 made it past the $9K profit target (green dotted line below). Here’s an overview of daily performance:

![](images/e4cb69d7-3d27-406b-9305-e3351b571284_2386x1302.png)

Instead of a funded account, however, I was told that I needed to make another $2,205 to satisfy the ‘consistency’ rule. The rule states that your best trading day can’t be better than 50% of your total. Here’s a snapshot of my Dashboard and the rule.

![](images/97e89162-e4d6-4dc4-98df-0b14fca6a3d7_2628x866.png)

***Do you see the warning telling me to split the remaining amount into two or more days to avoid another increase?*** The note implies that I need to take another two days to comply with the rule, but **this is false**. Here’s the calculation for determining the minimum profit needed to meet the consistency rule:

***Minimum extra profit needed = (2 × Best-Day Profit) – Current Total Profit***

***Minimum extra profit needed =*** 2 × 5,602.56 = 11,205 - $9,000 = 2,205

I wanted to test the rule so I made over $2,205 on the next trade. Here’s the trade report:

![](images/0d70a94c-9714-4acb-bfb2-d5fd1da52ab5_2480x2036.png)

Thankfully, I was right. It did not take two days because the rule is connected to your highest day. As long as you don’t make a new high you should be okay.

I’m not sure what they’re trying to pull here. By all account this is a reputable firm, so I’m willing to say that the “split it up” note is a one‑size‑fits‑all caution to help you manage your evaluation. That said, it’s also a confusing and border line misleading message that could cause a trader to extend the time it takes to pass, which increases the cost of the evaluation.

The main takeaway here is that you only have to split it up **if your next win** becomes your **biggest‑ever day**. In my case, $2,518 < $5,602, so I was in compliance even though the note *suggested* otherwise.

Here’s the final Dashboard:

![](images/248d9e79-de9b-4077-bb13-b3cd53180980_3142x962.png)

As you can see, I finished up $11,642.

So that’s one $50K account and one $150K account funded.

What about the other two $150K accounts?

I failed one, and I’m still working on the third one, which is up $7K ($2K more to go). I’ll keep you posted on the progress made.

#### New Prop Firm Hunt

So we’ve had a bit of a setback, but I think we’ll be better off for it in the end. I know a few of you have suggested Apex, even though rules state that automated trading is not allowed. I’ve also heard good things about Tradeify.

It’s going to take a minute to get my head around our options in this space. I’ve created an html based ***Prop Firm Cheat Sheet*** that I’ll be referencing/updating over the next month or so. You can download it now at the bottom of this post. I’d love to get your feedback.

In Part 6, I’ll provide an update on platform reviews, and I’ll tell you my favorite method for finding winners. It was found with a reinforcement learning algorithm trained on trade data from January to June of this year.

#### LLM Strategy Update

In case you’re new, this experiment started because I wanted to see if an LLM could create a strategy to pass a prop firm evaluation. A proprietary ("prop") trading firm trades its own capital, not client funds. Traditional firms hire salaried traders; modern "remote" firms allocate capital to independent traders and split the profits instead.

My approach: I interviewed several leading AI systems (Claude 3.7, Claude Opus 4, Manus, Grok3, OpenAI3, OpenAI4.5, and OpenAI 3 Pro) using the prompting techniques described in [Part 1](../../ats-research/2025-05-03-using-ai-to-pass-funded-trader-evaluations/index.md). Each model developed a strategy tailored to specific prop firm parameters. The code revealed risk management features I hadn't considered before. I am particularly interested in Strategy 101 (also available for download at the bottom of this page), a strategy created from the best features of top performing strategies. Unfortunately, it was just enabled this week, but it’s off to a great start.

Here's a quick overview of how each LLM-created system is performing so far. The first column is the strategy, followed by net profit, start date, number of trades, Max MAE, and Avg MAE. You will also notice a few ATS strategies on the table that fit the "evaluation strategy" profile.

**Note:** Claude Opus 4 and OpenAI 03 Pro LLM are the latest/most advanced models available. They were released after this experiment started, which is why they have a later start date. Strategies Claude Opus 4, OpenAI 03 Pro and 99 have not been published yet. Strategy 100 is available for download below along with the other strategies published from previous posts in this series.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/0a04118d-a2af-4225-af7e-4f056ca2734b_1486x988.png)

*All strategies use NQ*

Key Observations:

- **Claude 3.7** is still in the lead but trending down from a high of $25K
- **Strategy 82** continues to do well but, like Claude 3.7, suffers from a high Max MAE, though Avg MAE is much better
- **Claude Opus 4** making its debut in third place with less than a month in the race. Unlike its big sister Claude 3.7 and Strategy 82, the Max MAE is much lower at less than $2K, with an average MAE less than $250
- **Manus** is hanging in there in fourth place with $6K, followed by another variation of Claude Opus 4
- **Strategies 99 & 100** continue to perform well with two of the lowest Max MAEs in the top 10
- **One variation of OpenAI 03 Pro**, GPT's latest model, has only made two trades but is doing well since its start on June 17
- **Strategy 101** has two variations on the board, but only one made it into the top 10. This strategy was just started this week and it's already showing very promising trends, especially for risk

All other strategy variations are doing poorly. Notably, both variations of Grok are off the table. I will continue to monitor these strategies, and will add a system from Perplexity as well.

If you have any questions, please send me an email.

Contact: Celan @ AutomatedTradingStrategies@protonmail.com

---

### Click [here](../../../downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/AI%20Created%20Strategies%20%28Grok%2C%20Manus%2C%20OpenAI3%2C4%29.zip "source: https://drive.google.com/file/d/1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/view?usp=sharing") to download OpenAI 03, OpenAI 04, Manus & Grok for NT8

### Click [here](../../../downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/Claude.zip "source: https://drive.google.com/file/d/1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/view?usp=sharing") to download Claude 3.7

### Click [here](../../../downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/Strategy%20101.zip "source: https://drive.google.com/file/d/1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/view?usp=sharing") to download Strategy 101

### Click [here](../../../downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/Strategy100.zip "source: https://drive.google.com/file/d/1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/view?usp=sharing") to download Strategy 100

### [html-based](../../../downloads/gdrive/futures-prop-firms-table__1IfZqqDmi36cdo-08wd56SIp8jFYmbyRT/futures-prop-firms-table.html "source: https://drive.google.com/file/d/1IfZqqDmi36cdo-08wd56SIp8jFYmbyRT/view?usp=sharing") Prop Firm Cheat Sheet (to view html, click on the link, download the file—*down arrow in upper right corner*—open downloaded file)

---

### Installation Instructions for NT8

1. Download strategies to your desktop; keep them in the compressed .zip file
2. From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On
3. Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

---

💬 [4 comments](comments.md)
