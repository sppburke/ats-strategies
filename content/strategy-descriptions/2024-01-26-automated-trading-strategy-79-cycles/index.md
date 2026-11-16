---
title: 'Automated Trading Strategy #79: Cycles & Trends'
subtitle: Using interconnected market cycles to your advantage.
date: '2024-01-26'
updated: '2024-03-03'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-79-cycles
slug: automated-trading-strategy-79-cycles
post_id: 140868767
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '79'
wordcount: 2374
comments: 0
reactions: 3
description: Using interconnected market cycles to your advantage.
cover_image: images/photo-1503416997304-7f8bf166c121-193b390dd1.jpg
downloads:
- file: downloads/gdrive/dsinput__1zf2rdMeeoipggl6QRS8JSFBe05kHSVcW/DSInput.zip
  source: https://drive.google.com/file/d/1zf2rdMeeoipggl6QRS8JSFBe05kHSVcW/view?usp=sharing
- file: downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/Strategy79.zip
  source: https://drive.google.com/file/d/1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/view?usp=sharing
---

# Automated Trading Strategy #79: Cycles & Trends

*Using interconnected market cycles to your advantage.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-79-cycles) · 2024-01-26 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Even with forward tests, there is no guarantee that performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

![total lunar eclipse](images/photo-1503416997304-7f8bf166c121-193b390dd1.jpg)

*Photo by [Mark Tegethoff](https://unsplash.com/@tegethoff) on [Unsplash](https://unsplash.com)*

The Turtle Trading System is a trend-following strategy that doubles down on sustained market momentum. Developed in the early 1980s by Richard Dennis and William Eckhardt, the system was part of an experiment. The goal of the experiment was to determine if trading was a skill that can be taught. They called the students "Turtles" after a turtle farm Eckhardt visited in Singapore.

The exact parameters used by the Turtles are detailed in "The Complete TurtleTrader: The Legend, the Lessons, the Results" (2007), but the overarching theme of the book is the need to have patience. Wait for the best time to trade so it’s easier to make a profit. Why go against the trend?

They found 14 traders by placing an ad in the Wall Street Journal and thousands applied. The criteria is unknown, but when you read the book it’s clear that the best traders were those that could bear the pain of **waiting**. Days and days of waiting for that signal—that’s trading.

> **Money is made by sitting, not trading.**
>
> **-Jesse Livermore**

If you haven’t heard of Jesse Livermore, it isn’t because of me. He was right 100 years ago, and he would be right today—the hard part about trading is waiting— but these days we can automate the ‘sitting’ function.

I trade on a simulated basis almost every day, but I only trade on a live basis when the odds are in my favor. And, in the same way that I use Ninjatrader because it allows me, someone with no coding skills, to automate the programming function, I use automated strategies as a way to automate the ‘sitting’ function. Part of that function is knowing when it’s time to stop sitting and start trading.

### For Technical Traders, Timing Is Everything

Humans monitor cycles as a way to gain some sort of understanding about ourselves and the environment, but we’re also hoping to use the knowledge to gain a strategic advantage. For example, according to Zillow.com, a reliable source of information regarding real estate trends and cycles, the best time to **sell** a house is March if you're trying to sell quickly; July, if you’re trying to maximize profits. Knowing this, as long as you had the option, why would you start listing a home during any other month other than March? It also means that listing your house after Labor Day is asking for a longer holding period. Conversely, it *also* tells you when the best time to **buy** a house is. The general rule is not going to apply to all houses—I’m sure vacation spots have a different behavior—but if you’re building a real estate portfolio, these might be some data points to be mindful of.

Trading is no different. Technical traders use data to be strategic about trade decisions with regard to timing. So what have I learned about ATS strategies after following them for one year in a simulated live test?

- some strategies are clearly better than others, but they all tend to ebb and flow. Which is to say, **they have their own cycle that manifests as trends in performance**. For example, Strategy 2 was doing great 6 months ago, but not so much today. It was a slow trend up and a slow trend down, as if the nature or structure of the market was changing and this was the “**[mudder](../../the-mudder-report/2021-11-02-is-the-holy-grail-of-automated-trading/index.md)**” for ***that*** particular market, which brings me to my next observation;
- the flow of performance for a strategy trends longer than market price and is therefore more predictable. Whatever fractal the market is cycling through lasts longer than short-term price trends, which makes them easier to track and take advantage of. Automated strategies or algorithms are a great way to track these fractal patterns.
- there are a few strategies that appear to do well regardless of market direction, but most strategies are highly correlated with the market; when the market does better than average, ATS strategies outperform. Put another way, the portfolio has a positive bias when the market trends up.

Based on this information, the best time to run ATS strategies is when the general market is trending up. Like the Turtles, we’re looking for a breakout, or at least the potential for one, *then* we want to use a diversified set of strategies to take advantage of these cycles.

**Note:** I’m not saying you can’t be profitable by simply trading the best performing strategies at all times, but there are degrees of profitability. As I reviewed in the most recent Mudder Report, many strategies did well without any kind of cherry-picking with regard to timing, but I’m trying to increase the win rate and profit factor of the current live test, while reducing the drawdown. The best way to do that is to employ some of the same tools I would use in manual trading. One of those tools is the use of cycles to determine the best time to trade.

> The desire for constant action irrespective of underlying conditions is responsible for many losses in Wall Street even among the professionals, who feel that they must take home some money every day, as though they were working for regular wages.
>
> Jesse Livermore

### How Can We Use Strategy 79 For The Live Test?

One thing they drill into you at B-school (at least they did 25 years ago) is the difference between technical and fundamental analysis. Fundamental analysts tell you what to buy, while technical analysts tell you when.

I wasn’t going to publish another strategy this month—there was too much going on with the Live Test—but I kept getting the same question: **How are you going to choose which strategies to run in the live test**? Strategy 79 seeks to help answer that question. As you can guess by the nature of this post, the answer isn’t as much about **which** strategies to run as much as it is **when**.

So let’s talk about the ‘when’ of things.

Here’s a chart of NQ for 2023:

![](images/c5ea1c87-4baf-405d-b170-42098a97e8b8_3775x2018.png)

As you can see, price is clearly trending up. So that’s where we are coming into 2024. If the **cycle**/trend continues, we may go sideways, but it will likely continue up.

I am also very excited because markets tend to trend up during an election year. Ever since I found out about this “election year” **cycle** I’ve been looking forward to seeing if I could somehow integrate that into the cycles I already monitor in 2024. To read more about the election year cycle, click [here](../2023-10-02-automated-trading-strategy-73-the/index.md). To read up on how well the election year strategy is performing so far, click [here](../../the-mudder-report/2023-12-26-the-last-mudder-report-of-2023-ats/index.md).

Naturally, it makes sense to start the ATS Live Test this year as well.

The hard part is figuring out the best months, weeks, days to trade on. In other words, if you have a portfolio that has a positive bias when the market is trending up, then you want to run those strategies in the best year, month, week, day of the year to support that bias.

While I generally only focus on intra-day strategies, the goal of this strategy isn’t to trade as much as it is to provide a **window for best trade opportunities** given what I’ve learned from the ATS forward test.

So getting back to that question: How are you going to choose which strategies to use? I’ll use Strategy 79 as a guide. I plan on using this strategy as a kind of calendar to help determine **the best days to run the ‘mudders’**. Right now, it’s looking like the time to start looking for the next window is February 5 - 8th. It’s also important to note that this overarching strategy does not take economic announcements or events into consideration. It also doesn’t take gaps, inter-day trends, support and resistance levels, etc into consideration. Some of these things must be handled manually, others are handled within the logic of the strategies.

I’ll talk more about how I’ll be selecting the best performing strategies for the current trend in the upcoming Mudder Report.

### Strategy 79 Description, Command Structure & Download (C#): A Market Heartbeat

My mother-in-law delivered babies for over 40 years. When she saw my trading screens over the holidays, she was amazed at how much they resembled a baby’s vital signs, which is to say, there was a discernible rhythm. Here’s a chart showing my favorite indicator to capture that rhythm for the market.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/5893cf48-7e28-4431-a89d-9a597f3d5b6d_2864x488.png)

This is the double stochastic of the MACD for NQ on a daily chart:

Can you see the cycle? The double stochastic of price is the same way. I’ve often remarked that the [double stochastic](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?double_stochastics.htm) (DS) of price looks like the heartbeat of the market. In general, when the DS is going up it means the energy is with an uptrend and vice versa. If it’s going up in a market that’s already trending up, you have a nice overlap of **two interconnected** cycles. Add to that, ten or so ‘mudder’ strategies that are performing well in the given market, and you have the makings of a very profitable strategy. I wouldn’t call it the holy grail, but it’s holy grail adjacent.

So I’m going to use this simple indicator to help define the best time in the cycle of a daily and weekly chart to trade. In particular, we’re looking for a long-range (12-13 day) trade pattern and we’re going to use the DS of MACD to zero in on it. Then I’m going to trade the best performing strategies in the forward test (those strategies with a high win rate and profitability) on these days. I’ll provide more detail about the exact parameters I’m using with the Live Test shortly.

While this strategy is set up to be a kind of “window for trading’ calendar for you, it can also be used as a strategy if you prefer daily strategies.

This is a chart of this daily strategy over the last twelve months using a **period of 14 for both the long and short side**. It assumes that you buy when the double stochastic of the MACD is rising and sell when it is falling. It’s just that simple.

Here’s a screen shot of performance over the last year:

![](images/bb6987b1-0b71-4ef3-813b-2f52005085c1_3831x1926.png)

Clearly, the strategy is profitable, but only because of the long side of the trade. In total, there are 24 trades in this ‘calendar’—12 long and 12 short—throughout the year. The longs represent your window of opportunity as 83% of the long trades were profitable, while only 25% of the short trades were profitable in the last 12 months. Going back to the Zillow question, why would anyone trade this strategy on the short side?

Here’s what the strategy looks like in chart form over the last year:

![](images/ab9a4004-c1c4-483f-afd7-a940f0a7d6df_3042x2040.png)

The best days to run the mudders are green. You can can see the indicator itself at the bottom and how it matches up with price. When it is rising, prices tend to go up, and when it is falling, prices tend to go down.

You can also play around with this strategy by optimizing for the long side only. When I did that, I got this:

![](images/fbe6410e-ec1f-4487-895a-dc2fded89317_3764x2106.png)

The long side (top) has a period of 14, but the short side (bottom) has a period of 89—the effect is more time in the long side of the market.

I am also looking at adding a net change conditional to the ‘calendar’. You may also want to try looking at longer frequencies of other data series like tick and/or volume at the 10K to 100K level. The best chart depends on the market, and you can find the best chart via an optimization like the one above.

Again, the point of this strategy is to give you an idea, based on a kind of market rhythm, of how to take advantage of larger market cycles.

As a side note, this is also the first time I’ve included trace orders as a property for strategy settings. You can toggle it ‘on’ via the Settings tab in the Strategy Builder. It’s a great way to help debug order behavior. For example, it can tell you that a previously submitted order was modified or why a limit order was ignored, ie, canceled due to expiration, etc.

Here’s a gallery of screen shots from the Strategy Builder:

![](images/c8eb1fb3-534a-47bc-a41d-bff8c059d07a_1842x1329.png)

![](images/a9e72446-47d9-4c29-a2b0-5e92903e4135_1836x1338.png)

![](images/7b7da989-a97f-4cc2-93c3-ce9e69835f6d_1847x1354.png)

![](images/699bca32-2ca5-4534-9432-ddfa8c2327ca_1833x1336.png)

*Strategy 79, Strategy Builder Tabs*

Note: TraceOrders will only show you what is happening when you submit orders, not what happens **after** the order is submitted. You can find that information in NinjaTrader trace logs.

The hunt continues…

- Live test update - started January 24. Look for an update around February 2nd.
- The first Mudder Report of 2024 - January 28th - 30th.
- Clean data test - Still incoming.
- There’s a lot going on behind the scenes. Timing is precarious so I don’t want to make any promises, but we’re definitely getting closer to that holy grail.

January is a big month. February is going to be even bigger. If you have any questions, please let me know or comment below. If I haven’t responded to you, please send your email to the following address:

Contact: AutomatedTradingStrategies@protonmail.com

---

### Download Strategy 79 for NinjaTrader 8 (C#):

**IMPORTANT** You will need to download the DS indicator that allows for inputs first.

### Click [here](../../../downloads/gdrive/dsinput__1zf2rdMeeoipggl6QRS8JSFBe05kHSVcW/DSInput.zip "source: https://drive.google.com/file/d/1zf2rdMeeoipggl6QRS8JSFBe05kHSVcW/view?usp=sharing") to download the DS input indicator.

### Click [here](../../../downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/Strategy79.zip "source: https://drive.google.com/file/d/1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/view?usp=sharing") To Download Strategy 79

Download the Strategy to your desktop, keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On

Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
