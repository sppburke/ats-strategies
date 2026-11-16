---
title: 'Automated Trading Strategy #68'
subtitle: 'Strategy 68 is a scalping/HWR strategy that made $54K based on a 12-month backtest. It has a win rate of 100% on 102 trades and trades up to 5 contracts. '
date: '2023-06-15'
updated: '2023-06-16'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-68
slug: automated-trading-strategy-68
post_id: 127145291
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- trading strategies
- ninjatrader
- automated trading
strategies:
- '68'
wordcount: 3406
comments: 6
reactions: 4
description: Strategy 68 is a scalping/HWR strategy that made $54K based on a 12-month backtest. It has a win rate of 100% on 102 trades and trades up to 5 contracts.
cover_image: images/1f88bf30-5f20-4190-9cfb-b4c2dbaf712d_2853x976.png
downloads:
- file: downloads/gsheet/trades-on-hwr65-using-semi-automated-strategy__1vJkmXvZ6WgpNu1nbJsaK3icDuxKZjO7WThfd9x0quq4/Trades on HWR65 Using Semi-Automated Strategy.xlsx
  source: https://docs.google.com/spreadsheets/d/1vJkmXvZ6WgpNu1nbJsaK3icDuxKZjO7WThfd9x0quq4/edit?usp=sharing
- file: downloads/gdrive/strategy2v2__1trAj5zHtvAHJfXa95MrY4EJEB7oGStbq/Strategy2v2.zip
  source: https://drive.google.com/file/d/1trAj5zHtvAHJfXa95MrY4EJEB7oGStbq/view?usp=sharing
---

# Automated Trading Strategy #68

*Strategy 68 is a scalping/HWR strategy that made $54K based on a 12-month backtest. It has a win rate of 100% on 102 trades and trades up to 5 contracts.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-68) · 2023-06-15 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use [backtests t](https://www.investopedia.com/terms/b/backtesting.asp)o compare historical strategy performance. Backtests are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy. To see the most recent backtest of all ATS strategies, along with strategy description links, click [here](../2021-08-06-strategy-descriptions/index.md).*

---

> ***This strategy is dedicated to Bubba, one of the most beautiful dogs I’ve ever known. He taught us how to be free and kind. Kona will never be the same.***

---

As a quick reminder, our goal is to find the holy grail of automated trade strategy.

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.

Strategy 68 is part of our high win rate (HWR) series that started with [Strategy 63](../2023-03-03-automated-trading-strategy-63/index.md). Here’s a performance chart of the backtest over the last 12 months.

![](images/1f88bf30-5f20-4190-9cfb-b4c2dbaf712d_2853x976.png)

Here’s a breakdown by hour of day:

![](images/9b6f922a-9e24-47ae-995c-c17664c201a0_2850x963.png)

…and day of week:

![](images/564baa09-4e13-4a94-9e7a-9d93e1d7454d_2862x1644.png)

This is a summary of trade stats for the backtest:

![](images/fdce38d0-82db-49bc-93f9-1adc2da2ab9c_2362x1953.png)

Strategy 68 made $54K on 102 trades. It has a win rate of 100%. In the absence of a draw-down statistic for HWR strategies we’re going to use max MAE as a proxy for max drawdown, which is $8,825 for Strategy 68—so this is the minimum amount you need to have in your account at all times while running the strategy. Keep in mind, this MAE occurred when the strategy was trading 5 contracts, which is the most it is set to trade. What’s more, it can only trade 5 contracts after making $8,000 in net income.

You could also choose to run this strategy on one contract, but according to Nick the Greek, you’re a sucker for leaving money on the table. In this post, we’re also going to explore how we can use the gambling secrets of a Vegas legend to help boost our HWR strategies even further. Let’s get into it…

---

### Nick the Greek, aka, Nicholas Andrea Dandolos

I love people watching. One of my favorite activities when I lived in Arizona was going to the casino. I would order Chinese food and play roulette while I waited for the order. The odds on roulette are miserable, but that’s not what I played for. I played for the ability to watch people. The thrill they had when they won. The writing and scribbling on pieces of waded up paper, napkins and palms of hand. Women and men with oxygen tanks, and fake everything, especially breasts, teeth and hair. Every age, every walk of life, every size and class — they would all take their seat at the roulette wheel. A wheel that was said to be impossible to beat by the great physicist and mathematician Albert Einstein himself.

In 1968, a controversial reporter named Ted Thackrey, Jr. reported on Einstein’s famous remarks in a series of articles titled “Secrets of a Master Gambler”. The fourth article discussed Nick the Greek, aka, Nicholas Andrea Dandolos. Evidently, Nick introduced the father of modern day physics to his ever suspicious Vegas cohort as “Little Al from Princeton—controls a lot of the action around Jersey.” Later, Thackery would publish the book Gambling Secrets of Nick The Greek, with a candid introduction from Groucho Marx:

![](images/b15a800c-a143-43b7-b553-1bd8982dd922_369x617.png)

*[Gambling Secrets of Nick the Greek](https://archive.org/details/gamblingsecretso00thac/mode/2up)*

In the book, Einstein discusses the odds of various games and wonders why someone would play a game with such poor winning odds.

> Indeed, Albert Einstein once made the flat statement no one could possibly win at roulette “unless he steals money from the table while the croupier isn’t looking.”
>
> But during the little mathematician’s visit to Las Vegas the Greek stopped off briefly at a roulette table, bought a handful of chips, plunked them down on red — won — and let them ride for two more spins, on which red also appeared.
>
> Then he cashed in, pocketed his winning and grinned at the scientist.

In the book, Einstein was apologetic:

> “Any questions?”\
> “One,” said Einstein.\
> “And it is . . ?”\
> “I was wondering if you would be kind enough to wash my mouth out with soap?”

According to Thackeray the event at the roulette wheel occurred when Nick was showing Einstein around the city:

> …when the great mathematician decided to make a brief stopover in the gambling capital during a coast-to-coast journey, it seemed only natural that The Greek should be waiting at the airport to greet him and conduct him on a special tour of the city’s **principal points of interest.**

In 1919, in the Graustarkian principality of Monaco, the Monte Carlo Casino was filled with names that made history: The Count of Paris, the reigning monarch of Spain and Denmark, the temporarily deposed King of Greece, a Vanderbilt or two, and one Rockefeller. Then there was Nick. A man that made a subtle mark on history that is rarely, if ever, talked about except in his conversations with Einstein. He also gave millions to charities, sent 29 of his friend’s children to college and paid hospital bills anonymously for thousands of people.

As the story goes, no one ever knew how old Nick was, but he was a well educated linguist (7 languages) and poet. A devotee of Plato and Aristotle, he lost both his father figure and fiance in the same day and grieved their loss at the race track. When he emerged from a four month depression, he had amassed a small fortune. He took that fortune to many places and finally to Vegas where he invested in a cafe run by his protege, Harry. Harry had almost blown his brains out after losing his life’s savings in a craps game. Nick gave him money to start anew. Here’s a quote from Nick explaining his relationship with money:

![](images/eb44f8e6-834e-4e0c-85fe-d9aa215ece2c_329x56.png)

This is the only logic that could possibly explain his career, which spanned 60 years. It is estimated that he won *and* lost $500M. In a game of poker, he took Arnold Rothstein "The Brain" for $605K. Rothstein sent him a Rolls Royce the next day as a token of his esteem. Nick sent it back saying he had no use for a car. When he died, the sum total of his possessions could fit into a shoe-box.

No doubt this lack of fear, which I quite frankly would **never** want to have, is what gave him an edge. He was never scared to lose. He had the ability to “quit” at any time (for more on artful quitting read the article [Why Quitting is Underrated](https://annieduke.substack.com/p/why-quitting-is-underrated)). This seemingly magical ability allowed more insights into games of chance than others (even the Kings and Queens of society) could afford, and he used this superpower to conquer the gambling world. Imagine what he could have done with the futures market.

### Wall Street Vs The Street Corner

![](images/9b00f49d-7a62-4bc4-90b4-0fa8ddcfd439_186x358.png)

If you’re a fan of the movie Trading Places (one of the best movies of all time), you know that there’s not a lot of difference between Wall Street and the street corner. This was especially the case back in the day when live trading floors existed. It is astonishing how much Jesse Livermore and Nick the Greek have in common. The former is arguably one of the best traders to ever play the game, the latter one of the best gamblers. While trading isn’t a game of chance, at the end of the day, both were experts at exploiting opportunity, and both would have exploited the hell out of a system with a 95% win rate.

There are many ways to define the holy grail, but one of the easiest would be a strategy with a 100% win rate. Finding strategies with a 100% win rate on the backtest is one thing, but do the strategies actually work? We’ve been working on finding HWR strategies for a few months now. Some have panned out, others haven’t.

The obvious challenge is finding HWR strategies with over 50 trades for the year, an annual net income over $10K and a low maximum Max Adverse Excursion (MAE). To do this, we’ve created a HWR template for the NT8 Strategy Analyzer (thanks for your help on this Steve) that I’ll provide for subscribers below. The template helps to turn almost any strategy into a HWR strategy. You can then use a framework like the one we’re developing in the [Mudder Report](../../the-mudder-report/2023-06-11-the-mudder-report-30-60423-60923/index.md) to identify and fix defects.

What else can we do to improve our win rate?

For this, we go to the masters of finding edge—professional gamblers like Nick the Greek. I’m currently making around $200-$300 a day using [Strategy 65](../2023-04-15-automated-trading-strategy-65/index.md). This HWR strategy has a win rate of 95% *without* the secrets of Nick the Greek, and 98% **with**. So far, 51 out of 52 trades is a win. This is essentially a scalping strategy. All trades are taken in the morning. It’s currently up $3,519; the first trade was made on May 25.

I’m looking forward to scaling up as the system allows and will keep you posted on how it goes. Click [here](../../../downloads/gsheet/trades-on-hwr65-using-semi-automated-strategy__1vJkmXvZ6WgpNu1nbJsaK3icDuxKZjO7WThfd9x0quq4/Trades%20on%20HWR65%20Using%20Semi-Automated%20Strategy.xlsx "source: https://docs.google.com/spreadsheets/d/1vJkmXvZ6WgpNu1nbJsaK3icDuxKZjO7WThfd9x0quq4/edit?usp=sharing") for the list of trades. *As a special note to all of you that worry about slippage; as you can see, slippage happens both ways. Each trade is supposed to make $100, but that amount changes based on how fast the market is moving. Sometimes it’s more than $100, sometimes it’s less.*

### The Trader’s Martingale

The Martingale system is the gambler’s version of a high win rate (HWR) strategy. The gist of the system is that you bet on red or black (both have a **50%** chance of winning). If you win, you double up. If you lose, you double your wager on the opposite color. The system has a 100% win rate as long as you have an unlimited bankroll. Talk about PTSD.

Can you imagine what gamblers like Nick the Greek would have done with a table that paid out 95% of the time instead of only 50%? No casino *in the world* would offer this table, but we can engineer this table in the markets with the use of HWR semi-automated trading bots. The market is different, but the idea is the same and much easier to employ. That’s why every year you’ll find a story about a kid from Berkeley or MIT that’s been banned from Vegas. They get banned for winning too much, not for cheating.

So what do these gamblers know that we mere mortals don’t? Well, from my research, there are five things that expert/professional gamblers like Nick the Greek know how to do that we can integrate into our process, some of which are already incorporated into the HWR Strategy Analyzer template:

<!-- paywall-break: everything below was behind the subscriber paywall -->

1. They’re always looking for the game with the best odds
2. They take profit often
3. They live to play another game
4. They leave/get up while they’re ahead
5. They know when to press their luck

The first three are integrated into the HWR strategy, but what about four and five? This is where the semi-automated part of this strategy comes in. You've got your HWR strategy in hand, now what? Do you enable it all day or get up while you’re ahead? Do you get up while you’re ahead or press your “luck” by adding contracts? This is the art-form, but it’s easier to master than the art of manual trading and, while it isn’t as much fun, I believe it’s more consistent as well. You can avoid the 5% by being strategic about **when you trade a HWR strategy**, and you can **disable the strategy once it makes a few profitable trades**. You can also **use more contracts after a few small wins**. This won’t help you to avoid the 5%, but it can help to cushion the blow when it happens.

The conundrum, which HWR strategy do you choose? That’s what we’re going to look into this summer. The goal is to find the strategy with a high trade count, 90% to 100% win rate, and a low maximum MAE. We’ll also be looking for a rarer kind of HWR strategy: a strategy with a 90% to 100% win rate and a 1 to 1 stop loss take profit ratio.

Using a 1 to 20 ratio creates an artificial HWR strategy, but it pushes all the risk to a small number of trades that can greatly impact net income. Eventually, if not well managed, the odds will catch up with you. On the contrary, with a 1 to 1 ratio (ie, 20 take profit to 20 stop loss) the odds will never catch up with you — no management required.

Finally, there’s the **unicorn** of the HWR strategy community, the rarest of creatures: a strategy with a 20 to 1 ratio, the opposite of the artificial HWR strategy that’s so easy to create with a 500 stop loss and a 20 take profit. We have a few of these, but the win rate is under 20% (Strategy 41a). Our ultimate goal will be to find a HWR strategy with a 20 to 1 ratio and a win rate over 90%. Quick challenge to everyone: if you can figure this out, I’ll give you a lifetime annual subscription;)

So we’ll be placing each HWR strategy into one of three categories:

1. Common HWR Strategies (Trader’s Martingale) - 1 : 20 take profit/stop loss ratio, easy to create. Must be well managed for long term profitability. 90 - 100% win rate. Low net income, characterized by low dollar profit and high dollar loss. Most an strategy with a slight edge can become one of these strategies just by placing a 1:20 take profit/stop loss ratio on it. Other attributes like time of day and day of week can be used to further refine.
2. Rare HWR Strategies - 1 : 1 take profit/stop loss ratio, hard to find but not impossible. Requires low max MAE.
3. Unicorn HWR Strategies - 20 : 1 take profit / stop loss ratio. Easier to do with a low win rate. Very hard to do with a high win rate over 90%.

Let’s start by turning Strategy 2 into the Trader’s Martingale.

### The Metamorphosis: From Strategy 2 To Strategy 68

We already know that Strategy 2 performs well as we’ve seen in the forward test.

![](images/6c45f332-5105-44aa-878c-51e1d1102fb2_307x403.png)

It’s currently in second place in terms of overall net profit. What is it capable of as an HWR strategy?

To find out, we’re using our HWR template to optimize Strategy 2 to find Strategy 68. These are the settings used to optimize Strategy 2:

![](images/a64dfc36-b9fa-4526-9d74-3e8c80c98f48_900x3192.png)

My apologies for the size.

And these are the results of the optimization:

![](images/8530c1fd-e106-4afa-93fd-a70c102ee036_2837x429.png)

The parameters for what we will be referring to as Strategy 68 are below:

- Data Series: 40 Minute, NQ
- 2 Contract Minimum: $1,500
- 3 Contract Minimum: $3,000
- 4 Contract Minimum: $4,500
- 5 Contract Minimum: $6,000
- Trades on Sunday: False
- Trades on Monday: True
- Trades on Tuesday: True
- Trades on Wednesday: True
- Trades on Thursday: True
- Trades on Friday: True
- Stop loss: 500 ticks
- Take profit: 25 ticks
- Hours: 4:15 am (EST) and 1:00 pm (EST) - *NOTE: The only way to run the full day is to break the strategy u pinto two parts.*

You’ll notice some interesting things in the parameters. In particular, an optimization on day of week combinations, which isn’t something we’ve been able to do before. We also have the take profit set to 25 instead of 20, and the contract size dictated by minimums of $1,500 for 2 contracts, $2,000 for 3 contracts, $4,000 for 4 contracts, and $8,000 for 5.

I also want to take a minute to assess risk. The table below is showing us that of the 100+ trades taken by this strategy, only 12 trades had an MAE at all, which is great.

![](images/aa0e49c4-20dc-4c2f-b4a4-9d962cba26d0_2862x891.png)

It’s also telling us that even though the strategy doesn’t have a drawdown (by definition you can’t have a drawdown with a 100% win rate), it did pull the account value down by $8,825. This is why we’ll be using MAE as a proxy for max drawdown on HWR strategies. This is also telling us that we should have a $10K account to run this strategy.

The NT8 Strategy Analyzer Template allows you to optimize on each day of week, time of day and/or contract size. The ability to optimize by day of week is a real game changer. I’m looking forward to seeing what it can do with the rest of our strategies, especially those strategies with a large number of trades.

This tool has helped me, and I hope it helps you as well. I look forward to your feedback on this. Is it worth adding a long/short optimization? Is there a better way to handle the time constraints?

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

One thing I love about trading is all the different people, disciplines and backgrounds it brings me in contact with. If you’re open, it will take you everywhere. It is truly one of the most interdisciplinary art-forms I know, and what’s more is that it requires a great deal of self mastery to be good. This is why you’ll find so many trading psychology books. By extension the takeaway is: if you master trading psychology, you will master trading.

Everyone that trades manually knows that the hardest thing about trading is getting over your ego and temperament. Enter automated trading strategies. It’s been a slow process, but today, 50% of my trading is manual and 50% semi-automated.

When I say semi-automated, I mean that I’m actively managing the automated strategy. In many ways, it is easier to develop an understanding for the movement of a strategy than it is the movement of the market. The best information comes from paying attention to how they move together. Does the strategy do well in rising markets, choppy markets, morning session, evening session, FOMC days, pre-FOMC days, etc. If I could write my dream program it would be something that was able to pinpoint time periods (weeks, days, hours) that are better suited for certain strategies over others. We’re getting there…

### Next Steps

- We’ve got the start of a new contract period so look for new strategies on the forward test.
- We’ve got a new invitation-only working group starting that I’m really looking forward to. Invitations are based on contributions to ATS. Those in the group can look for strategy development ideas over the next two weeks.
- I’ve been having a lot of fun using NT8s AI Generate. I had to buy another laptop to run it, but I’ve managed to find a few strategies that I’d like to run in the forward test as well. Look for those in a month or so.
- I’ll also be doing a deep dive into Strategy 44. This is the clear leader in the forward test so far. I want to figure out why.

There’s more, but I can’t list it all out here.

The hunt continues…fun times ahead!

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 68 for NinjaTrader 8 (C#):**

## **Click [Here](../../../downloads/gdrive/strategy2v2__1trAj5zHtvAHJfXa95MrY4EJEB7oGStbq/Strategy2v2.zip "source: https://drive.google.com/file/d/1trAj5zHtvAHJfXa95MrY4EJEB7oGStbq/view?usp=sharing") for Strategy 68 (G-Drive)**

The NT8 Strategy Analyzer Template is included in the strategy. Strategy 2 is the strategy used by the template and Strategy 68 is the strategy found by using the template to optimize on day-of-week and time-of-day. To use another strategy, replace Strategy 2 with the new strategy. If you would like a template with no strategy, please let me know.

### ***NOTE: The Strategy will download as Strategy2V2 not Strategy 68.***

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm). You can also download the platform and use for free (unless trading live) by going to their website: https://ninjatrader.com/.

---

💬 [6 comments](comments.md)
