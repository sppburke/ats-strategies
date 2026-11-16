---
title: 'Automated Trading Strategy #58'
subtitle: Strategy 58b is my third attempt at automating my own personal trading strategy. Over the last 3 weeks, it made $7K on 35 trades and 94% of those trades were profitable (backtest).
date: '2022-12-03'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-58
slug: automated-trading-strategy-58
post_id: 88048616
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '58'
wordcount: 2658
comments: 3
reactions: 1
description: Strategy 58b is my third attempt at automating my own personal trading strategy. Over the last 3 weeks, it made $7K on 35 trades and 94% of those trades were profitable.
cover_image: images/985b0f3d-84de-43ed-b447-9b0b3f61d0e1_2531x585.png
downloads:
- file: downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/Copy of Strategy 58.zip
  source: https://drive.google.com/file/d/1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/view?usp=share_link
---

# Automated Trading Strategy #58

*Strategy 58b is my third attempt at automating my own personal trading strategy. Over the last 3 weeks, it made $7K on 35 trades and 94% of those trades were profitable (backtest).*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-58) · 2022-12-03 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. **Backtests are based on historical data, not live data.** There are no guarantees that this performance will continue in the future. Trading futures is **extremely risky**. If you trade futures live, be prepared to **lose your entire account**. We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

As a quick reminder, our goal is to find the holy grail of automated trade strategy as defined below:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return on max drawdown greater than 500%
- Maximum daily net loss of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- More than 253 trades annually

We haven’t found the holy grail yet, but we get closer with every strategy. For links to all strategies click [here](../2021-08-06-strategy-descriptions/index.md).

---

---

For this strategy we’re taking a slight detour from our goal as defined above.

**The challenge**: create a strategy that can pass a funding evaluation.

While I have no interest in re-tooling the hunt for the holy grail of automated trading strategies to a hunt for a strategy that will pass a funding evaluation, I think it’s fair to say that our paths tend to cross. Though the evaluation is more restrictive, and the profit split increases the profit factor required to break-even, we share common goals. Furthermore, there’s no regulation or legal requirement involved in the funding agreement, which is fairly standardized and accessible regardless of your geographic location or background.

I think it’s also fair to say that funding programs are growing in number and the competition is changing the landscape. The natural progression is a loosening of rules.

So, why are funding evaluations so challenging?

Most funding programs use your peak (fluid) account value instead of your end-of-day account value to measure drawdown, which has the effect of penalizing you for **not taking profit**. It also penalizes you for market volatility. So a volatile market like NQ is going to be much harder to pass the evaluation with than a less volatile market like RTY. You may also want to restrict your trading to certain times of day when prices are naturally less volatile and/or only use micro contracts.

Now, we attempted to answer this question/challenge from one of our subscribers last year and I wrote this post in response:

> **[Can You Use Our Automated Trading Strategies To Obtain A Funded Trading Account?](../../ats-research/2021-10-19-can-you-use-our-automated-strategies/index.md)** — Automated Trading Strategies, 2021-10-19

I wish I could say that I passed the evaluation because I used one of our strategies, but I didn’t. I passed the evaluation using *my own very manual day* *trading strategy*. I’ve tried to automate this strategy many times, but to no avail. So we walked away from the subject of funding evaluations and did not return until around September of this year. Why did we return?

I think we’re ready to trade a strategy live, but I’m still very hesitant. So, we decided to look for ways to mitigate the risk with the use of a funding partner.

I think it’s important to say that the funding partner game has changed **a lot** in the last year. There are more funders and less rules. I predict the landscape will become more and more competitive throughout the coming year, which is great for traders like you. I’m even seeing programs with static (instead of trailing) drawdowns and end-of-day trailing drawdowns — which is equivalent to our current model for strategies with an end-of-day close.

We’re currently testing several strategies out using the Apex funding program. Two strategies blew up in the first week, however, both of the micro contract strategies were still in play. This is where we were after Week 3:

![](images/bbe61685-b54c-461a-8bcb-ff7e37244c7e_577x91.png)

*As reported in the Week 10 [Mudder Report](../../the-mudder-report/2022-11-29-the-mudder-report-20-112022-112522/index.md)*

I’ll provide an update to subscribers in the Week 11 Mudder Report coming out on 12/4. Now that Substack’s new chat feature is available for both Android and Apple users, I’ll also be starting a thread dedicated to passing the funding evaluation shortly. I also want to thank Damien for his input on this — it has been very helpful. Indeed, I got the idea for a hybrid (manual/automated) strategy from his latest comment, which I’ve copied to the bottom of this post. Subscribers can read all of Damien’s deft comments in the [Week 8 Mudder Report](../../the-mudder-report/2022-11-14-the-mudder-report-20-110622-111122/index.md). If you have anything to share or add re: evaluations, this is the place to do it.

Still, and maybe it’s just because of my nature, but I’m disappointed. We can do better. I can do better. Our goal is to create the holy grail of automated trade strategy, not a newsletter with 100+ strategies.

So, I’m going to give it another shot. I know my personal strategy works (for both our hunt and the evaluation), it’s just a matter of figuring out a way to automate it.

---

### Strategy 58: Third Time’s The Charm

This is my personal strategy. And, this is my third attempt at automating it on ATS.

If you’re a trader, this won’t be anything new in terms of strategy, but it will provide a shared framework. If you’re not a trader, my hope is to provide a quick tutorial that will inspire you to develop your own version of this strategy.

Let’s get started…

If you’re not familiar with trading, the average price chart looks like this:

![](images/2a9065f8-6917-4c55-9b81-465e37b762c7_2536x607.png)

This is a 60 minute price chart for the RTY contract and it represents approximately 36 trading days.The vertical lines represent a new trading day or session that begins at 6pm EST and ends at 5pm EST.

If you trade, however, you see much more than the novice trader. In the same way that a tracker looks for clues along a trail, traders instinctively start looking for price patterns. We define these price patterns with trend lines and price levels. So the chart above becomes the following with price levels:

![](images/71ee76c9-2df2-4229-abe3-9b49a4edb3c1_2532x589.png)

Can you see the five additional blue lines?

The additional blue lines represent price levels. You can think of these lines as traffic lights that are prone to congestion. Money/orders get stuck in these areas. Pivots and price reversals are common along these levels.

And this is what it looks like if you add a trend line:

![](images/c43c75ac-addc-4664-b394-81a7fe56e4b8_2531x585.png)

Suddenly, something that looked random, takes shape. This is the trader’s pollen path. And, these are some of the best places along that path to find what we’re looking for:

![](images/985b0f3d-84de-43ed-b447-9b0b3f61d0e1_2531x585.png)

This is an RTY chart, but this process works for every instrument. In other words, market structure exists for every instrument that’s traded via dutch auction in the market. To learn more about how and why that is, click [here](../../ats-research/2021-08-25-what-can-auction-mechanics-and-market/index.md).

The question is, how can you write an automated strategy that can take advantage of these opportunities? You have to have a way to determine your own price levels or pivots.

### How To Determine Price Levels

I like to create my own levels like you see above. You can also use indicators like the ones below to help do this for you:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- Camarilla pivot (weekly)

  ![](images/b4d38360-6e07-459c-ab83-812a9e963dae_1037x370.png)
- Fibonacci Pivots (weekly)

  ![](images/770201e5-3b5a-4e41-b9a3-82342b9b80f5_897x339.png)
- Pivots (weekly)

  ![](images/0df5b335-189d-4de6-9df5-9a90944bfb9b_899x404.png)
- Woodies Pivots (weekly)

  ![](images/a53ef961-095f-435b-8b48-ceeb4ac7e5fb_890x344.png)

These are only a few of the indicators traders use to help find levels. Again, I like to use my own lines/pivots, which are easy enough to create if you trade and follow a particular market.

If I were to create my own price levels in terms of support (bottom) and resistance (top) for the RTY chart above they would be:

- Resistance 1 = 1900
- Support 1 = 1877
- Resistance 2 = 1911
- Support 2 = 1833

The order of these price levels is important and will be used to automate the strategy. Here’s a visual of these price levels.

![](images/50f8d626-c9e5-40e5-bc3e-6e67f88276c6_1110x375.png)

One thing I also like to do is create optimizations around price levels to help verify. For example, you can create an optimization around 1700 and 1950 for any one variable (Resistance 2, Resistance 1, Support 1, Support 2). If you’re interested in this methodology, let me know in the comments below and I’ll create a quick tutorial.

Now what? You want to **sell at resistance** levels and **buy at support** levels. That’s what this strategy does. The hard part, which is also dynamic and manual, is what we just did — determining your price levels for resistance and support. This is why traders are always sharing price levels. It’s a code and sharing the code reinforces its effectiveness.

Strategy 58 is by far the most hands on automated strategy we’ve published. It requires you to input four price levels before it will work: Resistance 2, Resistance 1, Support 1, Support 2. The good news is that these price levels don’t change every day. The price levels above were good for the last 16 days. On November 10, the price broke out of the price level.

![](images/d3126911-b693-4bd4-b317-30aeea424573_2531x585.png)

So, we can run a backtest on Strategy 58 for November 11 through the end of this week using the same price levels above and get an idea for performance.

As you can see in the performance chart below, we get a net profit of $3K and a profit factor of 1.63 on 52 trades:

![](images/e46a834a-58af-4c04-a6eb-388ebfef1365_1747x890.png)

This is essentially my trading strategy. I’ve kept the stop loss and take profit at: \
 \
Take profit: $280

Stop loss: $200

I’ve done this because you’ll need to use stops to complete an evaluation for funding. However, my stop loss is usually around $1,000 so my profitability looks more like this:

![](images/ec2e7541-b6f1-4de0-9a48-f47b642c573d_1747x857.png)

We’ll call this second variation 58b. You’ll notice the percentage of profitable trades kicks up to 94%, net profit increases to $7K and the profit factor is 4.61 on 35 trades over the time period 11/11/2022 to 12/2/2022. And, this is what the daily breakdown of Strategy 58b looks like over the same time period:

![](images/2d7b8d3f-8560-4106-868b-07724559757a_655x320.png)

You’ll notice that trades are not made every day of the backtest period. You’ll also notice that we go from having a maximum drawdown of $1,000 for Strategy 58, to $2,005 for Strategy 58b.

Now let’s talk about how to create this strategy.

### Strategy 58 Description, Command Structure & Download (C#)

Strategy 58 is a strategy that focuses on price levels.

This is an example of what the strategy looks like in chart form:

![](images/4ee7d583-5429-4497-bf78-ad06cb527063_1162x543.png)

Prices tend to bounce around like a ping pong ball between price levels until something knocks it out of range. This is why this strategy works with and *without* tight a stop loss.

### Command Structure:

The basic structure for Strategy 58 is as follows:

**Enter Short when:**

- Close crosses above Resistance 1 (Line 2)

**Enter Long when:**

- Close crosses below Support 1 (Line 1)

**Enter Short when:**

- Close crosses above Resistance 2 (Line 4)

**Enter Long when:**

- Close crosses below Support 2 (Line 3)

***Additional details:***

- Data Series: RTY, 1 minute. You can run this strategy on any instrument, but you will need to input prices levels for that market.
- **Calculate on each tick, not close**
- Stop loss: $280 or $1,000
- Take profit: $200

### Creating the strategy in NT8 Strategy Builder

These are the default settings for the strategy in the NT8 Strategy Builder:

![](images/54b6b5d2-b171-43e5-a223-98c04e36f6f6_815x548.png)

This is the Inputs and Conditions tab from the strategy. It shows all the variables we’ve added to create a stop loss, take profit, support and resistance levels.

![](images/f481d7a4-4e52-4b80-a5bd-f96a5f12752c_820x544.png)

This is the first tab in the strategy from the NT8 Strategy Builder.

![](images/fce0be2e-fb29-4fb2-83d0-07a5e0a99973_824x548.png)

When you click on edit, you will notice the indicator **Constant Lines**. You’ll need to input Line Values in the Parameters section for the Constant Lines in the indicator. **You also need to be sure that the correct Live Value is selected for the plot.**

![](images/0f6cb239-b407-40bb-b872-b18e9b3e22e8_698x772.png)

Now we need to do the same thing for each tab.

This is the second tab in the strategy from the NT8 Strategy Builder.

![](images/81864aca-73c3-4289-b4b6-d997c25d4c67_820x547.png)

This is the third tab in the strategy from the NT8 Strategy Builder.

![](images/6b3363a6-0652-4f5b-942a-db754880ad10_826x549.png)

This is the fourth tab in the strategy from the NT8 Strategy Builder.

![](images/d4f6c743-2ab0-4b0f-b0a4-d0e9554b72dd_824x556.png)

Finally, here’s the last tab for stops and take profit orders:

![](images/d89f08d9-4826-472f-bf63-86971e6590f3_821x551.png)

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 58 (personally I love it), but I also recognize that it is one of the most difficult strategies we’ve published. That said, I think some of you will appreciate it. It isn’t fully automated, but it incorporates dynamic changes that help it to adapt to the market.

Clearly we need to do more testing on this strategy because it is difficult to backtest over long/extended periods due to changing price levels. This was my biggest concern and the reason the strategy was delayed. As much faith as I have in the underlying strategy, I’m still at odds with its automation. Only time will tell.

If you have any difficulty developing price levels, please let me know and I’ll consider writing an additional tutorial. I’ve given you several ways to find levels of support and resistance (indicators and optimizations), but the best way is to practice finding these levels yourself or find a trader that publishes their levels so you can verify your own. I am considering publishing my daily levels, but it won’t be until the new year.

The hunt continues…

Strategy 59 will be published on December 15. If you have any questions about duplicating results, please let me know or comment below.

---

---

## **Download Strategy 58 for NinjaTrader 8 (C#):**

## **[Click Here](../../../downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/Copy%20of%20Strategy%2058.zip "source: https://drive.google.com/file/d/1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/view?usp=share_link") (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

*Performance Chart Column Definitions:

- **Strategy** - The name of the strategy.
- **Trades** - The number of trades used in the backtest to analyze performance. Our goal is ~1,000 trades for comparison.
- **Start date**- The beginning date of the backtest.
- **End date** - The ending date of the backtest.
- **# of days** - The number of days in the strategy.
- **Drawdown** - This refers to the maximum drawdown statistic, which provides you with information regarding the biggest decrease (drawdown) in account size experienced by the strategy. Drawdown is often used as an indicator of risk.

  *Drawdown = single largest Drawdown*

  As an example, your account rises from $25,000 to $50,000. It then subsequently drops to $40,000 but rises again to $60,000. The drawdown in this case would be $10,000 or -20%. Take note that drawdown does not necessarily have to correspond with a loss in your original account principal.
- **Return on Max Drawdown** - We’ve added a dollar value for max drawdown along with a measure of return (return on max drawdown), which is calculated by dividing net profit by the max drawdown. In this way, max drawdown is considered the max capital investment. You can use the dollar value of max drawdown as a proxy for how much capital you need to trade the strategy. And, the higher the return on max drawdown, the better the strategy is in terms of risk/reward.
- **Percent Profitable** - This is a metric that shows the number of winning trades divided by the number total trades.
- **Profit** - The net profit made on the strategy for the backtest.
- **#trades per day** - The average number of trades made per day using the strategy.
- **Profit / Day** - The average profit made per day.
- **Profit / Trade** - The average profit made per trade.
- **Lowest daily new profit** - The worst performing day of the strategy in the backtest.
- **Highest daily net profit** - The best performing day of the strategy in the backtest.
- **Profit Factor** - Gross Profit divided by Gross Loss
- **Lowest daily cumulative new profit** - The worst performing day on a cumulative basis.
- **Highest daily cumulative net profit** - The best performing day on a cumulative basis.

---

Originally posted in the Week 8 [Mudder Report](../../the-mudder-report/2022-11-14-the-mudder-report-20-110622-111122/index.md).

![](images/56210201-7b09-4f9d-86af-59c24c00edd3_660x684.png)

---

💬 [3 comments](comments.md)
