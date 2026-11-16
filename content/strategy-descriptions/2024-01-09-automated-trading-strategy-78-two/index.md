---
title: 'Automated Trading Strategy #78: Two NQ Scalping Strategies'
subtitle: When modeled, 78v1 makes $8K on 1 contract, $80K on 10 contracts annually. 78v2 makes $100K on 1 contract, $1M on 10 contracts annually. I'll be putting both in the Q1 forward test.
date: '2024-01-09'
updated: '2024-01-11'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-78-two
slug: automated-trading-strategy-78-two
post_id: 140453880
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- futures trading
strategies:
- '78'
wordcount: 2571
comments: 0
reactions: 8
description: When modeled, 78v1 makes $8K on 1 contract, $80K on 10 contracts annually. 78v2 makes $100K on 1 contract, $1M on 10 contracts annually. I'll be putting both in the Q1 forward test.
cover_image: images/a590a33e-1453-4121-82c1-bec69767242c_680x682.png
downloads:
- file: downloads/gsheet/subs-ats-strategy-78__1_IYgTM74CiliD1uRYQeGRTBxJhqAUQgvrfpStNQhUYg/Subs-ATS Strategy 78.xlsx
  source: https://docs.google.com/spreadsheets/d/1_IYgTM74CiliD1uRYQeGRTBxJhqAUQgvrfpStNQhUYg/edit?usp=sharing
- file: downloads/gdrive/dsinput__1zf2rdMeeoipggl6QRS8JSFBe05kHSVcW/DSInput.zip
  source: https://drive.google.com/file/d/1zf2rdMeeoipggl6QRS8JSFBe05kHSVcW/view?usp=sharing
- file: downloads/gdrive/strategy-78-v1__1ryPu5zjKYDs4Wd8Qu74RuzkqQ8_5SCvX/Strategy 78_v1.zip
  source: https://drive.google.com/file/d/1ryPu5zjKYDs4Wd8Qu74RuzkqQ8_5SCvX/view?usp=sharing
- file: downloads/gdrive/strategy-78v2__11Vr6698nOcpMNCYt68gLCg8nMrdo_Ktf/Strategy 78v2.zip
  source: https://drive.google.com/file/d/11Vr6698nOcpMNCYt68gLCg8nMrdo_Ktf/view?usp=sharing
---

# Automated Trading Strategy #78: Two NQ Scalping Strategies

*When modeled, 78v1 makes $8K on 1 contract, $80K on 10 contracts annually. 78v2 makes $100K on 1 contract, $1M on 10 contracts annually. I'll be putting both in the Q1 forward test.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-78-two) · 2024-01-09 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

> ---

I’m a big fan of the AI’s ChatGPT and Perplexity. In particular, their ability to assimilate large amounts of information and find patterns. Some say these generative AI programs can offer nothing new, but such a claim can only be made by the one observing a thing.

What I am most struck by is the ability to grasp concepts like god. If it can grasp concepts like god, why not the holy grail of automated trade strategy?

A good example of this is something I like to refer to as the “final bunny”. Joe Rogan coined the phrase after showing a series of pictures ChatGPT had created to depict an increasingly happier bunny.

[▶ YouTube video (L7QBNcccR5Q)](https://www.youtube.com/watch?v=L7QBNcccR5Q)

The bunny starts out as just a regular happy bunny, but with each request for a ‘happier’ depiction, the bunny grows more and more psychedelic in nature until it turns into what is ostensibly a fractal. One could argue that the final bunny is at least one AIs depiction of god.

If you haven’t seen the depiction here’s an [overview](https://www.reddit.com/r/ChatGPT/comments/1839fgo/asking_gpt_to_make_a_bunny_happier/?rdt=62576); it starts with the first picture in the upper left and flows to the right, then repeats on the next row and the next.

![](images/0a238862-f544-4835-a83b-68b02864d91c_675x684.png)

![](images/2cf92cc5-d0c6-4a98-85c9-527983257974_504x522.png)

![](images/69a4d4ec-2509-4df8-a0ce-191144556191_528x540.png)

![](images/6087650a-7e77-46cc-9766-382d8cdab706_513x504.png)

![](images/0514de04-6184-466a-96c3-beb894545954_524x520.png)

![](images/9bb3324a-d507-4ad2-bf2a-8a015584277b_680x682.png)

![](images/35d2eb55-ec1f-4a4c-b801-6888a33c408b_626x657.png)

![](images/51f0ad41-f917-4596-8977-081b32ee863b_571x602.png)

![](images/2bfdf96d-a752-4aee-bb2e-35ea8901edcd_546x571.png)

*Chat GPT Artwork Depicting The Final Bunny*

As a lifelong student of ancient text, the final bunny looks like a mandala to me:

According to [AsiaSociety](https://asiasociety.org/exploring-mandala).org mandalas are:

> **…Buddhist devotional images** often deemed a diagram or symbol of an ideal universe.

So there seems to be some cross section of belief between AI and what has become known in our culture as ancient wisdom, at least when it comes to a depiction of nirvana.

#### Is There A Final Bunny of Trading?

So I’ve been obsessing over this term ‘final bunny’. I’m constantly trying to work it into a conversation—as I’ve managed to do in this post. It was all I could do to not make it the title. Of course it wasn’t long before I wondered if I could apply the concept of a final bunny to our pursuit.

While I was able to glean several ways to improve profitability, neither ChatGPT or Perplexity really helped (shocker). I *did,* however, go down a fascinating rabbit hole with regard to a connection between fractal patterns and frequencies that might provide insights on the relationship between trading systems and the frequency of bar formation used for the data series (minute, tick, range, volume), but I’ll leave that to a future discussion.

Still, the thought experiment helped to articulate the final bunny in trading—not what it is, but what it could do. The final bunny of trading, if articulated in a way that all would agree on, is the **guaranteed** trade; a trade that is **always** profitable. I know that’s not a revelation for most, but it helps me to anchor the hunt.

Before going any further, I want to take a moment to say that anyone that tells you that a guaranteed trade exists is either a fool or hopes they’re talking to one. The hope is that by trying to articulate what a ‘final bunny’ is, like the concept of infinity, it gives us a placeholder—something to conceptualize as a goal. We might be able to get close to some form or rendering of it, but the actual thing itself cannot exist.

In the same way that most disciplines cycle between application and theory, market theorists do as well (from M&M to Keynes, I have yet to read a seminal economics paper that was based in reality). If you’re a trader you know that in “theory” the holy grail is most likely a scalping/pivot strategy of some sort. Theoretically, I can articulate what the strategy is, but the application is the final bunny.

We’ve covered pivots, most recently in [Strategy 58](../2022-12-03-automated-trading-strategy-58/index.md), but what is scalping?

Here are a few definitions I found on the web:

- [Corporate Finance Institute](https://corporatefinanceinstitute.com/resources/wealth-management/scalping-day-trading-technique/) - A day trading technique where an investor buys and sells an individual stock multiple times throughout the same day.
- [Investopedia](https://www.investopedia.com/articles/trading/05/scalping.asp) - Scalping is a trading style that specializes in profiting off of small price changes and making a fast profit off reselling.

This is a bit like saying that a rainbow is a bunch of pretty colors.

Then you get definitions like this one from [TD Bank](https://www.td.com/ca/en/investing/direct-investing/articles/scalping):

![](images/59a09312-e43d-4d98-a385-bcbb62b9e430_1675x385.png)

To their credit, this is only an excerpt of a larger piece, but it makes no sense. The absolute worst time to scalp is when you’re expecting a big market event because if the price goes against you, it will go against you hard. You don’t want event driven volatility, you want a market that is predictably volatile at certain times.

So what are we looking for?

Like the definitions above suggest, there’s a vast chasm that exists between theory and application when it comes to scalping. In theory, the best scalping strategy is a strategy that runs on a 1-minute chart taking small wins consistently throughout the day. In practice, I can’t figure out a way to do this with any consistency, though I’m still developing a few ideas that I hope to share with you in the coming months. If you have one and would like to share, please let me know.

Theoretically, a scalping strategy is one quick, guaranteed trade after another. The size and speed of the trade makes the task of catching that final bunny easier than a long range strategy. Practically, a scalping strategy takes small wins and rarely has *some* small losses. Small is where I tend to get stuck. What can we do?

1. We can Frankenstein a scalping strategy with a Martingale (large stop loss and tight take profit), but it requires the ability to sustain a large loss *or two*.
2. We can also focus in on rare, but highly predictable, trade opportunities.

We’ve been focused on the latter for the last two months, but not specifically with the intent of creating a scalping strategy. So I asked two of the students I’m working with to give it a try. One came up with something that was great in theory, but he could never pull it off in the application. Welcome to the hunt guy! The other developed a strategy that resulted in decent results and she agreed to let me share that strategy with you. These are the results:

![](images/f7729849-0ba5-484c-9f20-93afea3c0e02_2619x1937.png)

It made 82 trades on a profit factor of 99. The net income is small, but that’s to be expected with a scalping strategy. The beauty of scalping strategies is in the ability to scale. For example, if I increase the number of contracts to 10, we go from a net profit of $8K to a net profit of $80K:

![](images/f4e72be6-bbb2-4fd2-8ae5-399a96c24f9a_2463x1930.png)

This only contains one side of the trade, so it might also be possible to increase net income by adding the long leg, which I’m going to do in a moment, but using a very different approach.

The beauty of scalping trades from a psychological perspective is that you’re in and out of trades quickly (average length of each trade is 4.20 minutes), but it also requires fast trades so it’s the kind of strategy that may not backtest well.

This is a great start, but my concern is that the data series this runs on is highly sensitive to changes in market conditions. Thankfully, we have a way to test that sensitivity, which means we can also improve it.

What’s the best way to test a strategy’s sensitivity to changes in market conditions? By measuring its sensitivity to changes in the **frequency of bar formation** in the backtest. So the question naturally evolves to ‘how do you build strength into a strategy that, when backtested, is highly sensitive to changes in the data series?’

Answer: Find a ‘hot spot’ or multiple data series to forward test on. In particular, we’re looking for a strategy with a high profit factor regardless of how you change the data series or the parameters (within a specific range). So you want your hot spot to be in this target range.

That’s what I created with the long leg of Strategy 78 (78v2). It is slightly different from Strategy 78v1, but uses the same logic.

Before we get into how to create and/or download the strategies, I want to give a quick update on what to expect from ATS for the rest of January:

- The rest of the month will be used to prepare for the live test with a start date of **January 24**. Look for a Kickoff memo around the 14th. It will cover:

  - the strategy selection process
  - the risk management system
  - performance update process
- The [Q1 2024 Backtest portfolio](../../newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md) was published at the end of December. I used the Q1 2024 Backtest portfolio to create the Q1 Master Forward Test. Forward test results are published in the Mudder Report. *To learn more about how to create your own forward test, click [here](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md).*
- The first Mudder Report of 2024 will be published around **January 28th**. It will include forward test updates on several portfolios. 2024 has already produced a few new ‘leaders of the pack’. Not all strategies make it the forward test, but I’ll definitely be adding Strategies 78v1 and 78v2.

January is a big month. If you have any questions, please let me know or comment below. If I haven’t responded to you, please send your email to the following address: AutomatedTradingStrategies@protonmail.com.

Now, let’s get into how you can recreate Strategy 78 for yourself.

### Strategy 78v1 & 78v2 Description, Command Structure & Download (C#)

<!-- paywall-break: everything below was behind the subscriber paywall -->

Let me preface by saying that the explanation of Strategy 78 is not as straightforward as I’d like it to be. At a high level, we’re testing both the strategy *and* the best way to run it given the limitations of the backtest. We’re learning how to interpret/read the backtest, and make adjustments.

Strategy 78v1 is the first strategy, other than AI generated strategies, that I’m going to share *unlocked*, which means that it can’t be edited or viewed using the Strategy Builder. I generally only use the Strategy Builder to create strategies, but this strategy was created by someone with a much better understanding for coding than I have (which isn’t saying much).

In a nutshell, the strategy enters a short based on a range of [double stochastic](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?double_stochastics.htm) values, but it uses the same data series: 86 minutes. If you don’t use this data series, it doesn’t work, which speaks to the strategy’s primary weakness.

The range of threshold values used for the double stochastic values is hard coded within the strategy. Here’s a screenshot of the settings used to find the best data series and parameters to use with the strategy once downloaded.

![](images/965bc407-0b61-4f1a-b7b8-a52e75773b03_724x1959.png)

The strategy is currently 450 lines of code so I’m not going to paste it here, but you can view the strategy by looking at it in the NinjaScript Editor once downloaded for clarity on the command structure. If you need any help with this process, or need help with understanding the command structure, please let me know.

Strategy 78v2 is the long version of 78v1. Instead of hard-coding a range of double stochastic values, however, we’re using a range of variable double stochastic values **and** data series. The hope is that by optimizing on the data series *and* the stochastic values, we’ll be able to focus in on a range to use for both parameters and the data series without overfitting.

Here’s a screenshot of the settings used to find the best data series and parameters to use with the strategy.

![](images/e740942b-8a98-467c-9df2-193e85b495bc_735x2013.png)

These are screenshots from the Strategy Builder:

![](images/23a6e942-7021-407e-9db2-981ebb8ed12c_1839x1623.png)

![](images/bab5199e-1c76-40b2-85a4-216281aeb123_1840x1341.png)

![](images/49d80b10-2179-40e4-b2d8-b9e5b7714a79_1851x1341.png)

![](images/452d6c9f-4493-4512-bb2d-d92404820030_1847x1341.png)

![](images/f274f4c0-51f8-4e7c-b2a7-d6ba866571d8_1845x1336.png)

![](images/b221e4b5-d135-42d7-9a4b-0eb8bd51a879_1858x1341.png)

*Strategy Builder Strategy 78v2*

The first thing you’ll notice is that the net profit amounts are small ($100 to $5,000), but we can fix this by trading multiple variations of the same strategy.

Which variations?

I asked for the results of the best 300 variations based on the settings above, and they all came back positive, which suggests a high degree of strength, at least within the range of parameters I’ve narrowed the hunt down to, but how can I forward test 300 variations? I’m not. Instead, I’m going to trade the top 32 variations that have a trade count of 33 or higher. That gets us to ~1K trades and $100K for the year on one contract. By extension, if we increase to 10 contracts, we’re looking at ~10K trades and $1M for the year.

Since these are all variations of the same strategy, we also need to understand how each of these variations might overlap and/or be correlated to one another. Ideally, there is very little, if any, overlap. The average trade time is less than 5 minutes, so time is on our side, but if you’re working a range of parameters on a range of data series, highly correlated entry times wouldn’t be that surprising.

I wanted to test this out so I took the trades from three different strategy variations and compared them to see if there were any overlapping trade dates. Here’s a spreadsheet of the [pivot](../../../downloads/gsheet/subs-ats-strategy-78__1_IYgTM74CiliD1uRYQeGRTBxJhqAUQgvrfpStNQhUYg/Subs-ATS%20Strategy%2078.xlsx "source: https://docs.google.com/spreadsheets/d/1_IYgTM74CiliD1uRYQeGRTBxJhqAUQgvrfpStNQhUYg/edit?usp=sharing"). It shows that only four days out of the year were overlapping, which is okay mechanically because I’ve increased the number of ‘**entries per direction**’ to 50 on the Settings tab, but it shows that each variation will likely have uncorrelated trade entry times. It’s not a definitive test, but it’s promising.

To be clear, I’ll be running 78v1 on an 86 minute data series and 78v2 using the 32 strategy variations listed on the right side of the spreadsheet above.

The hunt continues…

- Live test - start date of January 24. Look for a kickoff memo around the 14th.
- The first Mudder Report of 2024 - January 28th.
- Clean data test - The [Q1 2024 Backtest](../../newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md) portfolio was published at the end of December. The backtest uses data from Ninjatrader’s historical servers. **This data is raw** in nature and contains many errors. I want to see if **the use of cleaned historical trade data** from Tick Data will make a difference in backtest results. I hope to receive and report on the results shortly. If the results are markedly different, we’ll create a second forward test portfolio based on the backtest using Tick Data’s clean data.

January is a big month. If you have any questions, please let me know or comment below. If I haven’t responded to you, please send your email to the following address:

AutomatedTradingStrategies@protonmail.com.

---

### Download Strategy 78 for NinjaTrader 8 (C#):

**IMPORTANT** You will need to download the DS indicator that allows for inputs first.

### Click [here](../../../downloads/gdrive/dsinput__1zf2rdMeeoipggl6QRS8JSFBe05kHSVcW/DSInput.zip "source: https://drive.google.com/file/d/1zf2rdMeeoipggl6QRS8JSFBe05kHSVcW/view?usp=sharing") to download the DS input indicator.

### Click [Here](../../../downloads/gdrive/strategy-78-v1__1ryPu5zjKYDs4Wd8Qu74RuzkqQ8_5SCvX/Strategy%2078_v1.zip "source: https://drive.google.com/file/d/1ryPu5zjKYDs4Wd8Qu74RuzkqQ8_5SCvX/view?usp=sharing") To Download Strategy 78v1

### Click [Here](../../../downloads/gdrive/strategy-78v2__11Vr6698nOcpMNCYt68gLCg8nMrdo_Ktf/Strategy%2078v2.zip "source: https://drive.google.com/file/d/11Vr6698nOcpMNCYt68gLCg8nMrdo_Ktf/view?usp=sharing") To Download Strategy 78v2

Download the Strategy to your desktop, keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On

Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
