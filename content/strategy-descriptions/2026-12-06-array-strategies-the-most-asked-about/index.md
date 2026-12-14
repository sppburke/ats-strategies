---
title: 'Array Strategies: The Most Asked About Strategies In The Forward Test'
subtitle: 10 Strategies, $505,421 in Net Profit in Under Three Months
date: '2026-12-06'
updated: '2026-12-07'
url: https://automatedtradingstrategies.substack.com/p/array-strategies-the-most-asked-about
slug: array-strategies-the-most-asked-about
post_id: 228120887
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- array strategies
- atsforwardtest.com
- jade
wordcount: 2570
comments: 2
reactions: 2
description: 10 Strategies, $505,421 in Net Profit in Under Three Months
cover_image: images/64b17fce-1ddc-4c46-b0d7-8603c65f391b_1229x689.jpg
---

# Array Strategies: The Most Asked About Strategies In The Forward Test

*10 Strategies, $505,421 in Net Profit in Under Three Months*

> [Original post](https://automatedtradingstrategies.substack.com/p/array-strategies-the-most-asked-about) · 2026-12-06 · Strategy Descriptions · paid subscribers

![](images/4b4b8aec-5502-4005-a1f9-7c10a45f4fac_1021x434.png)

**[Click Here For The Forward Test](https://atsforwardtest.com/)**

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

I have a jade plant. She was a gift: all branch, no leaves at first. I put her in a corner window and neglected her until rediscovered six months later. A jade plant stores water in its stems and leaves and can sit a long time without any, and that’s what she had been doing. I immediately repotted her, gave her water and put her in the sunlight. Over time I started to see small leaves, about the size of a thumbnail. I was just thrilled.

When summer came I decided to put her on the front balcony—a place where few plants can survive the full sun. After two months, some of her leaves had grown ten times larger and turned a beautiful shade of purple on the inside. She was glorious.

![Jade plant 12/5/2026](images/64b17fce-1ddc-4c46-b0d7-8603c65f391b_1229x689.jpg)

A jade plant can live about 100 years, and people pass them down from one generation to the next. She grows about two inches a year and can reach six feet, which is why a big one has usually been in a family for decades. Some people call her the money plant, and in feng shui she’s kept by the front door for prosperity. Without enough light she grows weak. With it she can outlive her owner. Same plant, more light.

It got me thinking, what else had I put in a corner? A friendship that only needs a phone call. A skill learned years ago and neglected. A book someone gave me that was never read. The software I open every day and know a tenth of. All of it is waiting for more light.

That question followed me into NinjaTrader 8. Was I giving it the conditions to do everything it could do? Five years ago I wouldn’t have been able to ask this question. Only now, with the help of Claude Code and AI, can I take these thought experiments to the next level. While I’m not quite ready for full-bore autonomous agent portfolio management, I *have* become very interested in different setups and configurations to optimize what NT8 can already do. What features was I not using or taking advantage of?

That is where this type of strategy came from. I’m going to call them **array** strategies.

## A Different Kind of Strategy

Most strategies on atsforwardtest.com do what you expect. They watch a market, wait for a setup, and trade.

Ten of the strategies on the Front Page right now don’t. They carry a small gold pill that says Array. An array strategy has no setup of its own. Every hour, a program outside NinjaTrader makes one decision for it: buy, sell or flat. For seven of the ten, that decision comes from the forward test’s results. The results of every strategy running in the forward test, more than 250 of them, get added up hour by hour into one combined series, and a rule reads that series the way another strategy reads price. The other three read the forward test’s fills in their own market.

Picture the kitchen of a three-star Michelin restaurant in the middle of service. Most strategies are cooks on the line, each watching one pan. An array strategy is the chef standing at the pass, where every plate goes by on its way out, watching the whole kitchen. When the kitchen is running well, falling behind, or starting to turn, that’s the information the array strategy trades on.

There are many strategy families on atsforwardtest.com, but the array family is the most asked about. 22 array strategies in the forward test and ten of them are performing so well they’re on the Front Page. That’s 45% of the array family. Together they show $505,421 of net, against $1,763,934 for the whole Front Page.

![](images/209d12cf-3967-4c32-96c2-7027b3419dd1_1283x794.png)

Strategy 195 accounts for $226,740 of that, a little under half. Every one of them has been running between 75 and 88 days, and three of them (195, 245 and 247) carry the Hot pill this week, which means the last fifteen trades beat the whole record.

This isn’t the first time someone has traded on the performance of other strategies.

- The closest idea is factor momentum. Tarun Gupta and Bryan Kelly at AQR studied 65 investment factors and found that a factor’s own recent return tells you something about its next one ([Factor Momentum Everywhere](https://www.aqr.com/-/media/AQR/Documents/Insights/Journal-Article/Factor-Momentum-Everywhere-JPM-Quant-19.pdf)). Sina Ehsani and Juhani Linnainmaa made the same case in [Factor Momentum and the Momentum Factor](https://www.nber.org/papers/w25551). Replace the factor with a forward test and you have Strategies 184 and 185.
- Equity curve trading is the version most retail traders know. A strategy looks at its own equity curve, usually against a moving average, and turns itself on or off.
- Multi-manager hedge funds have the center book, a pool of capital run centrally that can take positions on top of what all the trading teams hold combined.
- Marcos López de Prado introduced meta-labeling in Chapter 3 of [Advances in Financial Machine Learning](https://www.oreilly.com/library/view/advances-in-financial/9781119482086/c03.xhtml) (Wiley, 2018). It puts a second model on top of a first one to decide whether its signal is worth taking.

Factor momentum reads academic factors month by month. Equity curve trading reads one strategy’s own curve. The array reads more than 250 live strategies at once, every hour, and it doesn’t switch any of them on or off. It trades a futures contract off their combined results. Three of the array strategies go a step further and read whether the forward test is active in a market at all. All of it runs through a text file and the file box in NinjaTrader 8, but the same concept holds across platforms.

## How the Signal Is Made

Paying subscribers can watch the signals on an hourly basis. In the ATS Research Lab at atsforwardtest.com, the What’s Working Now tab has an Array Strategies panel. Each strategy shows what its file says this hour: Buying, Selling or Flat. It’s refreshed every hour, the same moment the strategy reads it. Every array strategy, including the ones that aren’t on the Front Page, is on the Full Forward Test tab.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![The Array Strategies panel](images/bb664c28-173f-4cde-8a23-d9adbbe4a0bc_1280x1180.png)

*The Array Strategies panel on the What’s Working Now tab at atsforwardtest.com. “Signal now” shows what each strategy’s file says this hour: Buying, Selling or Flat.*

The jade plant sent me looking through NinjaTrader’s settings, and the feature I stopped on was the file box. A NinjaTrader strategy can have a file box in its settings, a place to type the path to a file on the computer. I was looking for novel ways to use that box, and this is one of the things that came up.

The file allows the strategy to see what the other strategies in the forward test are doing. It’s a plant in a corner; **the file is the light.**

So we’re using a file to get at more of what NinjaTrader 8 is capable of doing, in two different ways. One looks at a signal from a single market. The other looks at the forward test.

Every hour, a program on my server works out each rule’s answer and writes it to a small text file as a single number: 1 to buy, −1 to sell, 0 for flat. On the NinjaTrader side there is only one strategy. It runs on 60-minute bars, reads its file, and takes the position the file says. If the file says 1 and the strategy is holding a sell, it closes that and buys. If the file says 0, it goes flat. If the file is missing or unreadable, it goes flat and stays flat. Every array strategy on the Front Page is a copy of that one strategy, running on its own account and pointed at a different file.

All of the logic lives in the program that writes the files.

## The Rules Behind the Ten

Seven of the ten read the forward test’s results. The input is the same for all of them. Take every trade from every strategy, add up the profit and loss by the hour, and you have one series that shows how the whole forward test did in each hour. It’s the view from the pass. Each strategy reads the rule in a different way. Here’s how six of the rules read the forward test.

![How six of the rules read the forward test](images/efe59d0d-ce3c-4781-98d4-b715e0c213df_1344x1180.png)

- Strategies 184 and 185 follow that series. Strategy 184 adds up the last 8 hours and Strategy 185 adds up the last 36. If the total is positive and bigger than normal noise for a stretch that long, the strategy buys NQ. If it’s negative and bigger than normal noise, it sells. Inside the noise it stays flat. The noise line is the standard deviation of the hourly series times the square root of the number of hours.
- Strategy 182 looks for acceleration. It compares the last 6 hours of the forward test with the 6 hours before that. If both point the same way and the recent 6 are bigger, it follows. Otherwise it’s flat.
- Strategy 181 trades one day of the week. It finds the weekday where the forward test has made or lost the most over its history, and it trades NQ in that direction all day, every time that weekday comes around.
- Strategy 223 trades one hour of the week. It sells at 19:00 UTC on Wednesday, which is 2pm in New York right now, and it’s flat the rest of the week. That was the best single day-and-hour combination in the forward test’s history when the rule was set. Strategies 181 and 223 don’t watch the kitchen. They read the reservation book. Every restaurant has a night of the week, and an hour of that night, that runs different from the rest. So does the forward test.
- Strategy 287 does what 184 and 185 do with a narrower input. It reads only the results of the strategies trading CL, and it trades CL. Every hour it tests five lookbacks from 3 to 48 hours against five noise lines and uses whichever combination made the most on the history so far.
- Strategy 195 reads the same combined series through a hidden Markov model. The model sorts every hour into one of three states by how the forward test is behaving: a quiet state, a strong winning state, and a rare state of very large losses. Strategy 195 buys in the winning state and sells in the other two. The model is a maître d’ who was never given the words slow, good and disaster. It watched six weeks of service, hour by hour, and found the three kinds of hours on its own.

The last three don’t read the results at all. Strategies 196, 245 and 247 read fills. Every hour the program takes the last fill price in their market, MHG, ES or MNQ, from any strategy in the forward test. If no strategy traded that market in the hour, the price doesn’t change. A regime model sorts each hour into one of two conditions: nothing happened, or the forward test was trading that market and price moved.

Strategy 196 buys copper when the forward test is active in copper and sells when it’s idle. Strategies 245 and 247 flip the script; they buy when the forward test is idle in their market and sell when it’s active.

Here are all ten side by side. In any hour that meets neither condition, the strategy is flat.

![](images/7dd299ae-38f1-408f-80f8-50664e1ab6d1_1225x1474.png)

The hidden Markov models were fitted once, on July 26 to September 5, and frozen. Every rule here was picked because it scored best on the history at the time it was set, with no out-of-sample check. The forward record is the only test any of them has had.

## What They Do Differently

Three things separate these from everything else on the site.

The first is the input. A normal strategy asks what price is doing. These ask what the other strategies are doing. Seven read their results and three read their activity. A single strategy sees one market through one lens. The array sees more than 250 strategies, many markets, many timeframes, every hour. When the whole forward test starts to win or lose together, the character of the market is showing through every strategy at the same time. **I use strategies as a substrate, a way to know what kind of market it is. The array is that idea turned into a trade.**

The second is patience. Each rule makes one decision an hour. The rules that follow a running total stay flat unless the reading is bigger than normal noise, and the calendar rules trade one day or one hour a week. Strategy 181 has taken 27 trades in 82 days. Strategy 223 has taken 10 in 88.

The third is the exit. There’s no stop and no target. An array strategy holds until its file changes or the session closes, and while the signal holds it can add to the position up to a cap set for each account.

Three months of forward results don’t settle anything. A rule can look brilliant right up to the week it stops working. That’s why everything here is forward tested.

## How to Build Your Own Array

I can’t share these strategies the way I share the others. The NinjaTrader strategy is a few lines that read a file, and on its own it does nothing. The signal is computed every hour, on my server, from the live results of the entire forward test. Without the whole forward test running behind it, an array strategy has nothing to read.

What I’m giving you here is the idea, and you can build your own. Run a group of strategies on sim accounts. Export their results every hour and add them up into one series. Write a rule on that series. The 8-hour rule is a good place to start: if the last 8 hours add up to more than normal noise, go with it, and if not, stay flat. Have the rule write 1, −1 or 0 to a text file. Point a NinjaTrader strategy at the file through its file box and have it take the position the file says.

One caution. The array is only as good as what feeds it. Two or three strategies won’t tell you much, because one strategy having a good hour only tells you about that strategy. Mine reads more than 250. The more strategies you have running, across more markets and timeframes, the more the array has to read.

## Final Thoughts

NinjaTrader didn’t change. I gave one strategy better light, and three months later ten copies of it are on the Front Page with half a million dollars of net between them. The array is one way to use the file box. There are more.

I’m now testing one hypothesis a day (automated), Monday through Saturday, against the forward test’s own record. I call this lab The Jade Room. Each one is a take-or-skip rule, like skipping trades in the first hour after a data release. A rule passes only if it beats leaving the strategy on, and beats 80% of random picks with the same number of trades, in both the earlier 60% of a strategy’s record and the recent 40%. And, just as cuttings from the jade plant can grow into plants of their own, a rule that passes can now become a new strategy and go into the forward test. The flywheel continues.

If you have any questions, comments or concerns, please contact me here: Celan at AutomatedTradingStrategies@protonmail.com.

---

💬 [2 comments](comments.md)
