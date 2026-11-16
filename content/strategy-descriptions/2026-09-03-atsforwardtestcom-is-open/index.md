---
title: ATS Research Is Now Open
subtitle: A research portal for subscribers, strategies à la carte for everyone else, and the forward test that holds both up
date: '2026-09-03'
updated: '2026-09-23'
url: https://automatedtradingstrategies.substack.com/p/atsforwardtestcom-is-open
slug: atsforwardtestcom-is-open
post_id: 213731008
type: newsletter
section: Strategy Descriptions
audience: everyone
entitlement: full
tags:
- Intermittant Portfolio
- Wave 4
- Intermittent Portfolio
- APMs
wordcount: 2433
comments: 0
reactions: 8
description: A research portal for subscribers, strategies à la carte for everyone else, and the forward test that holds both up
cover_image: images/1aa16191-15a0-4ce5-9326-92f50512b1ed_3828x1924.png
---

# ATS Research Is Now Open

*A research portal for subscribers, strategies à la carte for everyone else, and the forward test that holds both up*

> [Original post](https://automatedtradingstrategies.substack.com/p/atsforwardtestcom-is-open) · 2026-09-03 · Strategy Descriptions · free

*Important: ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live. Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading. Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation. There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)*

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

There are three questions I get at least once a week:

1. Can I see the backtests for all your strategies?
2. What’s your best strategy?
3. Can I buy a strategy à la carte?

All three now have the same answer, and it’s a website I built as an extension of this newsletter.

First, the difference between a backtest and a forward test, because it’s the reason the site exists.

A backtest is a bench test for the machinery: orders fire when they should, stops sit where you drew them, nothing blows up on a rollover, etc. Whether the machinery makes a profit is a separate question for the forward test.

Backtest the operation. Forward test the P&L.

Two papers help drive this point home.

The first one tried to make backtests ‘trustworthy’ by using a score. [The MinervaScore](https://arxiv.org/abs/2608.23808) grades a backtest on four things:

1. how many versions you tried before this one worked,
2. how curve-fit the result looks,
3. whether there are enough trades to trust it, and
4. whether it kept working when the market changed.

It rolls all of that into one number, the way a credit score does. On fake market data, where the authors knew which strategies were real and which were lucky, it picked the real one 99 times out of 100. Then they tried it on real markets. In their words, the score “showed no significant forward relationship in a population with limited surviving edge.” In plain English, the strategies it graded highest did no better going forward than the ones it graded lowest.

[The second paper](https://arxiv.org/abs/2608.27734) tried to catch the cheaters/overfitters. The authors had Claude-class AI come up with trading strategies, kept a record of every single one it tried, and raised the bar for each new one. Two different AIs, up to a hundred tries per run, commissions and slippage included.

What happened?

**Not one strategy made the cut**. Then they ran a test on the test: they slipped in a strategy that could see tomorrows prices, a cheat, and it posted a Sharpe of 35. The usual statistical checks for curve-fitting passed it.

Put the two together and you get the argument you already know the answer to: no matter how hard you try or how much better the simulation is, grading the past harder doesn’t work, and catching cheaters after the fact doesn’t work either. So the answer to question one is a forward test you can watch, not a backtest you can download.

**Enter [atsforwardtest.com](https://atsforwardtest.com)**

Ninety-seven strategies deep (and counting), I understand if the word strategy factory comes to mind, so I’ll be clear about what this is. Most of these strategies (80%) were built without AI at all, by hand, over years. AI came in afterward to take that work further than I ever thought imaginable: it pressure-tests the record, runs the studies continuously, and monitors the whole fleet. I’ll get a bit more into how in a moment.

#### **The Website**

![](images/33f17a59-4bfb-4547-9ff8-f240660a3b62_1059x445.png)

Three questions, one address: [atsforwardtest.com](https://atsforwardtest.com). Here’s a look at the Front Page.

![](images/1aa16191-15a0-4ce5-9326-92f50512b1ed_3828x1924.png)

*[atsforwardtest.com](https://atsforwardtest.com)*

The front page is the answer to questions two and three. It’s the shelf: the strategies whose forward-test record bubbled to the top; each card carrying its own record down to worst day and best hour. Lease one or buy one, no newsletter or membership required.

Now the question I know I’m going to get: are all strategies published [here](../2021-08-06-strategy-descriptions/index.md) on the website and vice versa? The answer is no. That’s one reason I built the website: what used to take weeks now takes a few hours (if that) with AI. It’s not unusual for me to add five strategy ideas to the incubator in a day. I can’t possibly write about all of them. When those strategies perform well, I move them to the forward test, and the best of the best make it to the front page of the website. So if you want to know my best strategy, that’s where it is, and the record next to it is why. This is where I’ll be pulling future strategies to introduce here as well.

On to ATS Research.

ATS Research is the answer to question one. It’s my own dashboard with the door left open. I started building this on Slack, but realized a website was the better option for visuals.

It runs $225 on its own, but it’s free while you’re subscribed here. Nothing to buy, nothing to sign up for separately. Use the email you subscribe with and you’ll receive a sign-in link. The rest of this post is about what’s inside the research area, which is the part I’m most excited about.

Let me say up front that early testers have called this area too analytical, which is fair. It holds the studies I run continuously rather than once. I would say roughly 50% of the studies come from actual research papers applied to the forward test. Every section below is a question I ask about my own book, and ATS Research is how I answer those questions on a rolling basis.

Currently, ATS Research is split into the following sections: Market State, Calendar & Research, Edge Stability, Institutional, Selection Models and the Full Forward Test. There’s also a terminal view that I use for a quick overview. Here’s a quick overview of what’s in each section:

- **Full Forward Test.** Every strategy running, including the ones losing money and by how much. This is the funnel behind the shelf, and it’s the direct answer to question one. It’s also your baseline: if your own strategy is beating the median of the book, you’re doing better than you think. One thing stays masked here, permanently, for every strategy whether it’s on the shelf or not: the exact data series — bar type and interval, the actual configuration you’d need to run it yourself. Everything else about the record — name, instrument, evidence stage, profit factor, net, trade count, days live, drawdown — is open from day one.
- **Market State.** What the live strategy array says about conditions right now, rebuilt hourly: how many strategies are finding trades, how easily size is moving, which kind of edge is paying, where and at what hour. This is a reading of the market’s character, so you know before the open whether this is a week for your kind of trade or a week to sit on your hands. It also carries the automated portfolio-manager (APMs) incubator—APMs are currently only available through this newsletter. I’m also setting all APMs in the incubator on the front page (best strategies), which is a selection process of its own.
- **Calendar & Research.** There’s an unprecedented amount of research being published that touches our hunt. So, in addition to the economic calendar there’s a daily review of new research with a line on why it matters, so you get the two or three that change how you trade without reading the forty that don’t. The two papers above came from it. I also have an agent specifically tasked with creating new strategies from the research papers provided.
- **Edge Stability.** Six measures of how the book behaves as a whole: crowding bursts (many strategies piling into the same trade), correlation fracture (strategies that used to move independently starting to move together), and whether the managers actually beat the strategies they’re built from.
- **Institutional.** What the professional money did: quant fund trends built from what eight of them bought, sold and hedged last quarter, and what speculators are holding week to week. You’re trading against these people. It helps to know what they had for breakfast, and which way they’re leaning before you fade a move they’re all in on. The institutional data on the site today is 13F-HR filings and CFTC Commitments of Traders. We’re working on going deeper, ie broader SEC filings, FDIC filings, legal actions, and cross-referencing them with strategies. Early work, no timeline yet.
- **Selection Models.** Coming in October. Picks locked before the period starts, scored on data the model has never seen, rescored daily, misses shown next to hits. The strategy-selection work several of you have asked for, and the longer answer to question two. We started this work in [Wave 3](../../ats-research/2026-06-07-wave-3-and-selection-model-update/index.md), and I’d like to see how those same selection models perform on the entire book.

Every section above has two views. Panel is the readable one (charts, prose, the reading underneath each number), Terminal is the dense one: everything on one screen in rows, for those who check ten times a day (like myself). Same data, same staged access; Terminal just skips the explanation once you don’t need it anymore.

The list isn’t finished. New studies go up as they’re built and as the record grows long enough to support them. For example, I’m currently testing a filter that reads a strategy’s lifetime record, so it measures level, not change. It seems counterintuitive, but a strategy can hold a perfectly good profit factor while trading nothing like it used to, the way a car can run well with depleted oil pressure, until it doesn’t. What I found is that often a change in how something trades shows up ***before*** it shows up in performance. The study is still building data, but the tab is already scheduled to unlock in November.

We’re also starting to look at novel data, ie satellite imagery, activity on newer exchanges, prediction-market pricing like Polymarket, cross-referenced against the strategies already running here. Nothing published yet. When there’s something worth showing, it’ll show up in ATS Research on the Calendar & Research tab.

I also plan on adding a stablecoins/bitcoin section in the fall to suss out some opportunities there. There are also 20 single-stock futures strategies set up, none of which has traded yet. Perhaps the biggest addition of all: we need more diversity. Currently the book is 68% NQ. That needs to change.

Your clock starts the first time you sign in. Day one you have Market State and Calendar & Research. After a week, Edge Stability. After four weeks, Institutional and the Full Forward Test. Which means nearly everyone reading this is still on day zero.

Most of the site opens the moment you sign in.

- Day 1: 20% off every lease · Market State · Calendar & Research · Edge Stability · Institutional · Full Forward Test
- Day 35: Selection Models
- Day 56: Behavior

Your clock starts the first time you sign in.

#### **Getting Signed Up**

Go to [atsforwardtest.com/members](https://atsforwardtest.com/members), or click ATS Research at the top of the front page. Enter the email you’re subscribed with and it sends you a sign-in link. No password.

#### **Who Checks This**

I don’t have a third-party auditor, but I do have 15 AI agents reviewing the record continuously, each holding one desk with a narrow remit.

I’ve given them names and job titles. That’s a convenience, not a claim: they’re agents, not employees, and nobody has a dental plan. The work is real, though. They’ve caught a filter measuring the wrong window, a page label that overstated how long a strategy had been trading, and a decision in my queue resting on a premise that had stopped being true.

Every morning the room convenes on two questions: what can we improve and what decision has sat unresolved the longest. If the same question comes up twice, they’re told so and asked only what has changed. On the third morning of one item, the room told the CIO that re-asking it was theater. He agreed and took it off the agenda. **I built a machine that has learned how to cancel meetings**. That may very well be the biggest accomplishment of the year.

The entire organization is judged on one metric: does the record improve. Not effort, not a well-argued note. More strategies, higher profit factors, higher net, higher win rates, everything up except drawdown and loss. Marek (CIO) carries a standing question layered on top of whatever the room’s actual daily topic is: is each desk’s goal tied to a measurable metric, and does that metric roll up to the improvement chart?

That said, there may still be errors on the page. If you have any questions or see anything that doesn’t look right, please let me know.

I truly think this format will give us more opportunities to hunt.

#### **We’re Still ISO the Holy Grail**

As a point of clarity, I’m still looking for the holy grail. That’s the whole project, and the portal, the forward test, and the shelf are additional tools for the search. In my view, these tools help us to cast a wider net.

One thing is certain, when the hunt conflicts with a better ‘product’, the hunt wins. If a study says a strategy should come off, it comes off. I’d like this to be useful to you, but I’m not trying to become a strategy vendor who happens to do research. I do research. Some of it turns out to be worth sharing.

Next on the list is merging what I track as Wave 4 with what the website’s forward test tracks. They’re two records of overlapping work, and the studies would be sharper as one.

I’m just thrilled to finally be able to bring this to you. Have a look. Tell me what’s confusing, what’s missing, and what else you might want to see in there that isn’t.

If you have any questions, comments or concerns, please contact Celan here:

[AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)
