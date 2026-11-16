---
title: 'Automated Trading Strategy #00: The Reverse Viking'
subtitle: 'Have we found the holy grail? Spoiler Alert: No, but I had to share this with you.'
date: '2023-06-29'
updated: '2024-04-29'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-00-the
slug: automated-trading-strategy-00-the
post_id: 129268011
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '00'
wordcount: 2950
comments: 4
reactions: 6
description: 'Have we found the holy grail? Spoiler Alert: No, but I had to share this with you.'
cover_image: images/photo-1508699540541-a695359977e3-49b377bbde.jpg
downloads:
- file: downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/Strategy 3v2.zip
  source: https://drive.google.com/file/d/1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/view?usp=sharing
---

# Automated Trading Strategy #00: The Reverse Viking

*Have we found the holy grail? Spoiler Alert: No, but I had to share this with you.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-00-the) · 2023-06-29 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart. The Q2 Update will be published shortly.

As a quick reminder, our goal is to find the holy grail of automated trade strategy. This summer, in addition to looking at different ways of using AI to improve the hunt, we’re also looking at the use of correlations and the use of ‘structure’ to improve performance; in particular, high win rate (HWR) strategies. It’s one thing to find an edge, but what else can you do to refine and improve that edge? That’s what I mean by ‘structure’; I’m referring to a set of features that can help to artificially engineer better outcomes regardless of edge.

---

I received an interesting email the other day from a trader friend (Thank you Marla) that thinks high win rate (HWR) strategies are fundamentally flawed. I have to admit, there is an *uneasiness* that comes along with trading a strategy that has great odds of winning, but low odds of winning ***much***.

The HWR strategy my friend is referring to is [Strategy 68](../2023-06-15-automated-trading-strategy-68/index.md), the Martingale of trade strategy (high risk/low reward). The Martingale is a gambling system used by players of roulette. While the roulette wheel may not have a memory, the market does and you’ll start to see price trends if you watch the market long enough. At some point the market becomes more familiar—like a great aunt or uncle that tells the same story over and over again.

This is what traders are referring to when they announce “price levels”. They are referring to familiar or “sticky” prices — these prices create friction because traders have studied the market and know that these are good areas to “hunt” for more opportunity. Some traders (not including myself) are better at this than others, but I can give you an example. I used to trade crude oil. My favorite trade was on the 62 handle. Any price level that ended with a 62 was sticky: 60.62, 61.62, 62.62 (especially 62.62), 63.62. As long as it ended in 62, the market would pause and either reverse or pullback and then continue later. You’ll find the same memory around open/high/low/close (OHLC) numbers. I’ll discuss this more in an upcoming post about price patterns.

I like to study how successful gamblers make sense of the world because unlike trading, where there’s a clear memory to piggyback on; they deal in games of chance or luck. For them, it’s a game of odds, not edge. The house has the edge and they know it. In their universe **the player is the hunted, and the house is on the hunt**. It really makes you appreciate the market even more.

### Why High Win Rate Strategies?

About a year and half ago, we compared several portfolio theories: portfolios with strategies with a high net profit, a portfolio with strategies with low drawdowns, a portfolio with strategies that have the highest profit factor and a portfolio with strategies with a high win rate. The portfolio with the lowest drawdowns performed the worst, and the portfolio with the highest win rate did the best. We ran a high win rate portfolio in Q4 of 2022 and Q1 of 2023 and it did well, however, lately it’s started to deteriorate. The source of the issue can be attributed to [Strategy 7](../2021-01-14-automated-trading-strategy-7/index.md), but it still makes you wonder about the merits of the theory.

In addition to deteriorating stats for the high win rate portfolio, I am also questioning the rationale. We know that the biggest issue with backtest accuracy is NOT slippage, but missed trades altogether. It took a great deal of investigation to figure this out and if I trace back, it’s the only thing that I can point to with certainty in support of the theory. This assertion led to a series of assumptions, the biggest one being that high win rate strategies do so well from a backtest perspective because even if the live test skips a trade, it won’t impact net profit by much. On the other hand, if you miss one trade of a low win rate strategy, it impacts your net income greatly. The obvious conclusion: we need to focus on HWR strategies; in particular HWR strategies with a low maximum MAE.

Getting back to what I was saying earlier, my friend is arguing that what this conclusion does not take into consideration is that while a missed trade won’t impact net income for HWR strategies as much as it will other strategies, a bad trade can. This is because HWR strategies that are “engineered” do so with the use of, and at the expense of, a low risk/reward ratio. Again, this kind of structure would be amazing for a gambler, but as a trader, we don’t have to settle with this.

So what’s involved in engineering a strategy that offers a high reward under low risk? Sometimes the best way to engineer the opposite of what you have is to reverse it.

### The Reserve Viking

![man laying on road tunnel](images/photo-1508699540541-a695359977e3-49b377bbde.jpg)

*Photo by [Nsey Benajah](https://unsplash.com/@nseylubangi) on [Unsplash](https://unsplash.com)*

I like to read good books at least three times, sometimes in different languages. It’s the same thing with TV shows—I’m on my 11th watch of Star Trek’s Deep Space 9— but my favorite show of 2023 is Succession. I’m still going through a bit of a show hole. By far my favorite term from the show is “Reverse Viking”.

The genius writers of the show used the term to refer to a move by the scion of the family to buy the company that was trying to buy his family’s company. Instead of being hunted, he *tries* to become the hunt-er. With one false valuation on the part of the acquirer, the target now has an opening to reach in and acquire the acquirer. Likewise, perhaps we can change the hunt from one in search of a high risk/low reward ratio to one in search a low risk/high reward ratio by reversing the structure.

The beauty of trading over gambling or even corporate games is that we don’t need luck. The market is abundant and time is on our side, especially with the use of automated trading alerts and strategies. We can engineer our own table for the market to play at—and the market is a great customer. I mean **who needs a Martingale when you can engineer a Reverse Viking?**

For Strategy 00 (The Reverse Viking), we’re going to reverse the Martingale structure in search of two things:

1. a low risk/high reward ratio (at least 20 to 1)
2. a percentage of profitable trades greater than 2x the inverse of the ratio (to account for missed trades).

The backtested performance of Strategy 00 is below. It has a risk / reward ratio of 26 to 1, and it’s profitable 25% of the time:

![](images/6e883302-86b5-4df9-832e-97314d7d9a84_2522x1883.png)

This strategy uses a risk management system to increase the number of contracts traded based on net income. At any point in time it trades from 1 to 5 NQ contracts depending on cumulative net income.

Based on a 1-yr backtest, this strategy made $568K. The average winning trade is $1,276 and the average losing trade is $49. It has a profit factor of 9 (meaning that it made 9x more in profit than it lost) and made ~2K trades over the year, which averages out to approximately 8 trades per day. Most importantly, it has a max drawdown of only **$1,200**.

This is what the strategy looks like on a cumulative net income basis over the period 6/24/2022 to 6/23/2023:

![](images/c402bc0c-f336-4e24-aabf-e24e75855b48_3042x1802.png)

This can’t be real. Spoiler Alert: *It isn’t. That is, it can’t be done…yet.*

Still, it’s worth noting that two years ago I would have said that the strategy above is the holy grail.

All attributes of our criteria have been met in one singular strategy and in one time period:

- Profit factor greater than 3 (check)
- Annual drawdown less than 3% (check)
- Annual return on max drawdown greater than 500% (check)
- Maximum daily loss is -$1,000 (check, the largest daily loss is -$350)
- Avg Daily profit greater than $1,000 (check)
- Less than 5,000 trades annually (check)
- More than 253 trades annually (check)

…so maybe it’s worth seeing if this strategy could work?

We’ve been impaled by a unicorn many times before so I know better than to get too happy. Still, this strategy has a minute based data series (not range or some other difficult bar calculation that makes simulations revolt) and a risk reward ratio that more than makes up for the probability of missing a trade.

I **know** I’m going to have a problem with this strategy when trading it live, but I also know that we’ve come a long way. I know that even flawed backtests have a story to tell and this one is showing us that there might be an entire universe of “structured'‘ strategies at our disposal if we figure out a way to improve latency. And, some of you know a lot more about how to make strategies ‘work’ than I do so I’m going to tell you how to recreate this strategy for yourself. I’ll also give you the download instructions for NT8 (C#) at the end of the post as well as screenshots of the 18+ tabs that went into creating this strategy in the NT8 strategy builder. Perhaps one of you is Neo.

So let’s get into how to recreate Strategy 00: The Reverse Viking.

### Strategy 00 Description, Command Structure & Download (C#)

<!-- paywall-break: everything below was behind the subscriber paywall -->

This strategy was found with the use of our new template. You can use the template to find some interesting HWR strategies with 100% win rate “pockets of time”. That’s what we’re doing with Strategy 3. We integrated Strategy 3 into the template to find Strategy 00.

Instead of creating an artificially high win rate strategy with a high risk / low reward ratio of 500 to 20 (meaning a stop loss of 500 and a take profit of 20), we’re creating an artificially high reward / low risk strategy (stop loss 2 and a take profit of 52). In other words, we’re creating a strategy with a low probability of winning and a high payout.

I know some of you are shaking your head right now. Any strategy with a tight stop loss is going to look great on a backtest and awful in a live test because the trades can’t be placed fast enough. Now you see why the name of this strategy is Strategy 00 rather than Strategy 69.

Two years ago I would never have published this strategy, but I’ve seen certain issues that I once thought unfixable ‘fixed’ over the last two years, so you never know. The issue, as you’ve probably realized by now, is that a tight stop loss is hard to implement, especially on a highly volatile market like NQ. It requires a surgical entry. In the time it takes for the indicator to trigger a response, the price has already moved 10 ticks.

The problem with the stop loss is that it’s not placed instantaneously. In some cases the price has already moved against you more than the stop. The order can’t be placed. This is a latency issue, not a backtest performance issue. If we can fix this issue, it might open up an entire universe of strategy variations, even when you take commissions into consideration.

Before getting into my ideas about how to increase the speed of order placement, let me explain the strategy.

For the optimization, we’re plugging the stop loss and the take profit with 2 and 52. It has a 25% chance of being profitable based on the annual backtest, which means the odds are greatly in our favor. One in four trades is profitable and the profitable trade makes ~26x the loss.

So Strategy 00 takes [Strategy 3](../2021-01-14-automated-trading-strategy-3/index.md) and places it within the HWR template, which I should probably rename. Ultimately, in the same way that it helps us to find HWR strategies, it also helps to find low win rate strategies with a high reward. This strategy has over 16 tabs so I had to split the slides up into three galleries:

### Gallery 1

![NT8 Strategy Builder](images/c8a65759-0e2e-424c-a471-e1a6edd3e7b4_1854x1894.png)

![NT8 Strategy Builder](images/18b117bc-bf03-42d0-9148-05e77134f045_1860x1899.png)

![NT8 Strategy Builder](images/697f8976-d2fc-42cc-8d9d-f1c5e2555b72_2288x1971.png)

![NT8 Strategy Builder](images/05bd5109-c81b-4d8b-af38-49d4f0c9fd84_2292x1959.png)

![NT8 Strategy Builder](images/92335db9-87b1-4295-8c7f-595e97790f7c_2295x1964.png)

![NT8 Strategy Builder](images/a2fafc8c-36c1-47ac-9695-e0f8c5e8fd8d_2290x1968.png)

![NT8 Strategy Builder](images/d1a12a66-b64c-4935-870f-cc87b9de1978_2299x1968.png)

![NT8 Strategy Builder](images/53de1e1a-17f2-411f-8c53-b4f9e159f2bd_2290x1966.png)

![NT8 Strategy Builder](images/ef0b2c44-de99-401b-a68f-d83dd146d998_2301x1959.png)

*Strategy 00 Slides 1 - 9 (NT8 Strategy Builder)*

### Gallery 2

![NT8 Strategy Builder Slides](images/d0136e17-e201-4b73-a0ec-be7e1bcc526e_2286x1964.png)

![NT8 Strategy Builder Slides](images/f31afb52-8779-48e9-87a2-9e48afca84c8_2290x1955.png)

![NT8 Strategy Builder Slides](images/faa6312c-55a5-460f-99cb-091cab265f20_2277x1944.png)

![NT8 Strategy Builder Slides](images/ab90e717-1d2c-4947-b479-6414efed3878_2304x1966.png)

![NT8 Strategy Builder Slides](images/52c28933-4f92-466a-a577-4795d80f069a_2295x1966.png)

![NT8 Strategy Builder Slides](images/73d98486-7706-4430-8060-8948d09ba248_2301x1962.png)

![NT8 Strategy Builder Slides](images/4f6dc189-334e-4da7-bb22-10693079e3ce_2270x1946.png)

![NT8 Strategy Builder Slides](images/9a9b387a-c047-4be0-b3f6-23e61d55cd65_2283x1957.png)

![NT8 Strategy Builder Slides](images/4e325f8c-fb31-4cde-8d00-83485639cab8_2304x1962.png)

*Strategy 00 Slides 10-18 (NT8 Strategy Builder)*

### Gallery 3

![NT8 Strategy Builder Slides](images/0bbe2de0-3038-4db0-9e6f-70892baff323_2292x1955.png)

![NT8 Strategy Builder Slides](images/ae9f2390-26f0-44f2-ae05-5d30224f2a09_2306x1980.png)

*Strategy 00 Slides 19-20 (NT8 Strategy Builder)*

And here’s a screenshot of the Optimization Settings used to find Strategy 00 (Note: Strategy3v2 = Strategy 00):

![](images/5ebaa849-3626-476b-98fc-32da638e902c_738x2797.png)

Now, what can we do to make this strategy work? More to the point, what can we do to increase the speed of order placement?

### How To Achieve Ultra-low Latency

When I asked ChatGPT how to increase order speed, one of the suggestions it made was to focus on latency. It then gave the following strategies to help improve latency:

1. *Choose a proximity-based data center: Opt for a data center or VPS provider that is geographically close to the exchange you're trading on. Proximity can reduce the physical distance and network latency between your trading platform and the exchange's servers.*
2. *Use dedicated network connections: Establish dedicated network connections, such as direct market access (DMA) or cross-connects, between your trading platform and the exchange. Dedicated connections bypass public internet networks and can offer lower latency and increased reliability.*
3. *Evaluate your internet connection: Ensure you have a high-quality, low-latency internet connection. Consider using a wired connection instead of Wi-Fi for better stability and lower latency. Test and optimize your network setup to minimize any potential bottlenecks, such as network congestion or router issues.*
4. *Select a low-latency data feed: Utilize a data feed provider that offers low-latency market data. Some providers specialize in delivering real-time data with minimal delay, allowing you to receive market updates faster.*
5. *Optimize your trading platform and code: Review your trading platform and code for any inefficiencies that could contribute to increased latency. Optimize your code for faster execution and reduce any unnecessary processing or calculations. Consult the documentation or support resources provided by your trading platform for specific optimizations.*
6. *Monitor and manage system resources: Ensure that your trading system has adequate resources to handle the demands of high-frequency trading. Monitor CPU usage, memory usage, and disk I/O to identify any performance bottlenecks. Consider upgrading hardware or utilizing cloud-based solutions to scale resources as needed.*
7. *Minimize unnecessary processes and applications: Close any unnecessary applications or processes running on your trading platform or computer. Background tasks and resource-intensive software can consume system resources and contribute to increased latency.*
8. *Consider co-location services: Some exchanges offer co-location services, where you can physically locate your trading infrastructure in proximity to the exchange's servers. Co-location can significantly reduce network latency and improve order placement speed, but it often comes with additional costs and requirements.*

It’s important to note that as I read through each of these points, they all come with their own set of risks as well which is an important consideration, but there *are* some areas that we can improve without an associated cost per trade.

Another possibility is the use of [simulated stops](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?simulated_stop_orders.htm), but I can’t figure out a way to use this within a strategy, only live.

We can also try using NT8’s list of [performance tips](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?performance_tips2.htm) to help.

So the best way to trade this is on a VPS as close to Chicago as possible, via your own broker (on a simulated basis of course).

To date, I am unable to get the strategy to work, so I debated on whether or not to even publish it, but either way it exposes a risk reward profile that we should be mindful of, even if it’s hard to implement. If we can find a way to make a tight stop loss work, it might open up a universe of possibilities that will work on any strategy.

I don’t really consider this to be a *real* strategy so I’ll be publishing Strategy 69 next week, but I wanted to share this with you.

Please let me know if you have any questions.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 00 for NinjaTrader 8 (C#):**

## **Click [Here](../../../downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/Strategy%203v2.zip "source: https://drive.google.com/file/d/1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/view?usp=sharing") for Strategy 00 (G-Drive)**

The NT8 Strategy Analyzer Template is included in the strategy. Strategy 3 is the strategy used by the template and Strategy 00 is the strategy found by using the template to optimize on day-of-week and time-of-day. To use another strategy, replace Strategy 3 with the new strategy. If you would like a template with no strategy, please let me know.

### ***NOTE: The Strategy will download as Strategy3V2 not Strategy 00.***

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm). You can also download the platform and use for free (unless trading live) by going to their website: https://ninjatrader.com/.

---

💬 [4 comments](comments.md)
