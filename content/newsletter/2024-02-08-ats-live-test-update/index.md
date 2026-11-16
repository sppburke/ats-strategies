---
title: 'ATS Live Test Update '
subtitle: 'Starting Account Value: $10K, Current Account Value: $10K'
date: '2024-02-08'
updated: '2024-02-08'
url: https://automatedtradingstrategies.substack.com/p/ats-live-test-update
slug: ats-live-test-update
post_id: 141432460
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1630
comments: 0
reactions: 0
description: 'Starting Account Value: $10K, Current Account Value: $10K'
cover_image: images/Mq6MUkTY8Fw.jpg
downloads:
- file: downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx
  source: https://docs.google.com/spreadsheets/d/1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/edit
---

# ATS Live Test Update 

*Starting Account Value: $10K, Current Account Value: $10K*

> [Original post](https://automatedtradingstrategies.substack.com/p/ats-live-test-update) · 2024-02-08 · Newsletter · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Even with forward tests, there is no guarantee that performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

One of my favorite channels on Youbtube is called AntsCanada. It’s about a giant rain-forest vivarium.This guy is **obsessed** with his vivarium. If you follow ATS, you know that I am also obsessed with people that are obsessed.

[▶ YouTube video (Mq6MUkTY8Fw)](https://www.youtube.com/watch?v=Mq6MUkTY8Fw)

The episode above came out a few days ago and I was particularly impressed because it included the introduction of one of my favorite plants to the vivarium—carnivorous pitcher plants. I have several Judith Hindles and I’ve always wanted to know how they would do in an actual rain-forest, even a miniature one.

***My*** vivarium equivalent has become the ATS 2024 Forward Test (*to learn more about how to start your own forward test, click [here](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md)*). Before I started this, the first thing I looked at in the morning were my charts. Now, it’s the forward test. Based on the performance of each strategy, I can tell you the direction of the market—I no longer *require* my charts to gauge market trends. I can tell you which strategies tend to perform well in certain markets and vice versa. I can tell you when there’s a real issue or when a particular strategy is ‘sick’ and needs to be fixed or adjusted.

Stats and metrics can tell you but so much. At some point, you just have to **sit and observe an animal in real-time.**

The [70+](../../../downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS%20Q1%202024%20Backtest%20%28Public%29.xlsx "source: https://docs.google.com/spreadsheets/d/1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/edit") strategy variations in the ATS Forward Test are developing a profile, a way of moving—they are their *own* animal. And, what better way to catch an animal than with an animal. So ATS Research has been working on ways to throw some ‘reigns’ on these strategies so we can use them to find the holy grail, but I’m getting ahead of myself.

What I’ll be singularly focused on for the duration of this test is a way to pull it all together. In particular, with regard to the Live Test, I’m looking for a more systematic way to:

- select which strategy to run,
- know how many contracts to run it on; and,
- when the best time to run it *is.*

I’m hoping this live test experiment will create the right environment from which to do it. I also hope we can **all** learn from the process so you don’t have to hit the same bumps in the road.

With that, let’s get into the live test update and what we’ve learned so far. I’ll also give you a quick update/overview of what’s in the strategy pipeline.

### Live Test Update

<!-- paywall-break: everything below was behind the subscriber paywall -->

**Starting Account Value:** $10K

**Start Date:** January 24, 2024. The test was started on the 24th, but on the 23rd I had some issues with my machines, including a database corruption. At the end of the day, I lost a week of data, but these things happen and we’re better off for it. Every time I have an issue, it turns into a win. The win this time is a better set up, a more secure system and more strategies.

**'No Trade' Dates:**

- No trades taken during triple witching. Weeks containing Mar. 15, June 21, Sept. 20, Dec. 20 - [NYSE Trading Calendar](https://www.nyse.com/publicdocs/ICE_NYSE_2024_Yearly_Trading_Calendar.pdf).
- No trades taken on FOMC rate action days: Jan. 31, Mar 20, May 1, June 12.
- I may run strategies on other days with big econ announcements, but only 30 minutes after the number.

**Risk Management:** This is a work in process. When we first started I thought it needed to be strategy specific, and it does, but I was also disregarding a very important part of the selection process: entry efficiency. I’ll discuss this more as I determine the best way to measure and use this metric.

**Current Account Value**: $10K. I’ve run strategies on two days. Both days made no trades, which was rather a good thing because the portfolio as a whole did not do well on these days. In other words, the strategies saved me from myself—twice.

Coming into this, the idea was to define the larger trend using Strategy 79, and it still is, but we’re working on a way to be more granular. We’re working on a way to create a kind of ‘profile’ for each strategy. The most salient metrics are the following:

- average time in the market (lowest)
- average number of trades per day (highest)
- prior day net profit (highest)
- prior week net profit (highest)
- prior month net profit (highest)
- profit factor over the last two weeks (highest)
- profit factor over the longest data period for the strategy (highest)
- daily, weekly trend in net profit and profit factor
- average max adverse excursion, MAE (lowest)

So what have I learned so far?

The ‘Mudder’ profile is as follows:

- may not trade every day, but when it does, it makes multiple winning trades
- has a recent track record for high net profit and profit factor
- likes to take profit more often than not
- is **entry efficient**

Entry efficiency refers to a strategy’s overall ability to capture the maximum ‘profit potential’ entry point and exit point of each trade. In particular, I’m looking at how close the entry price was to the best possible entry price during the trade. The exit efficiency measures how close the exit price was to the best possible exit price during the trade, but I am not as concerned with this. From a risk management perspective, optimizing your entry point not only helps to define selection criteria, but a stop loss, particularly if you can narrow it down to profitable trades, but I’m getting ahead of myself again.

I made a general announcement with [Strategy 79](../../strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md) that I would be using it to determine the best time to run the strategies. This is still a good strategy, but we need something more consistent for the ‘beginning game’, which is the most critical part of the hunt.

I’ve doubled a few large accounts, but I also lost two $30K accounts and a $10K account before that happened. That was manual trading, not automated trading—the game is slightly different, but the rules are generally the same. Like any other hunt, how you start can make the difference between success and failure. If you get eaten on Day 1, **there is no Day 2**. This can be a hard lesson to learn unless you’ve had the experience of losing an account.

From a longer range perspective, we’re probably in need of a minor market correction, but it could take a few weeks for that to start, meanwhile, I think we have a nice window of opportunity to run those strategies that perform well in a certain market and I’m hoping that opportunity comes around the end of next week or the beginning of the following week. I’m also preparing for the best strategies to trade when the correction comes, like [Strategy 57](../../strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md).

With that said, I know some of you had something different in mind. Some of you wanted me to test one strategy, perhaps our best performing strategy from the 2023 forward test—[Strategy 44](../../strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md), and we’re working on a way to make that happen soon. Some of you wanted me to trade one strategy every day. I get it. There are many different ways to conduct a live test, but I’ve said from the beginning that the goal of *this* Live Test was to test the “moving target” theory. If you want to know more about that theory, click [here](../../the-mudder-report/2021-11-02-is-the-holy-grail-of-automated-trading/index.md).

Another common concern, which is quite valid, is the need to automate the selection process, but that’s part of what this test is about. The selection process *is* a work-in-process. It is a very different process than trading manually so I’m hoping this test, and the use of a small account with live funds, will flesh out some insights and techniques that are impossible to learn with a simulated account. As I always say, I’m willing to play the fool if it will get us ***all*** closer to the holy grail.

### What’s in the pipeline

ATS Research is working on several projects that I can’t talk about now, but, well….it is nothing like anything *I’ve* seen before. We’re also working on a risk management system for all strategies. I hope to present those to you in the March/April time frame.

There are many other surprises in the works, including two new strategies that I plan on introducing this month. I’m working on a strategy that is based on one of my favorite music and dance forms—jazz—that seeks to find an underlying rhythm. The hard part is taking advantage of that rhythm without over-fitting. I’m also working on a selection process that uses a voting system based on the performance of other strategies as a signal, as well as a new structure for running strategies altogether that might help to both define and manage risk by working a trade based on the ‘strength’ of the signal. I want to thank Jacob for sharing that idea.

The goal is to find the holy grail and it’s going to take some truly ‘outside-the-box’ thinking to make it happen. I hope we get there together.

I'm open to questions/comments/concerns/suggestions.

**These are truly exciting times!**

Contact: AutomatedTradingStrategies@protonmail.com
