---
title: 'Automated Trading Strategy #65'
subtitle: This portfolio has a backtested win rate of 91.86% on 639 trades over a one year period from April 1, 2022 to April 1, 2023. It made $61K and has a combined profit factor of 2.54.
date: '2023-04-15'
updated: '2023-04-16'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-65
slug: automated-trading-strategy-65
post_id: 114792931
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
strategies:
- '65'
wordcount: 1860
comments: 9
reactions: 4
description: This portfolio has a backtested win rate of 91.86% on 639 trades over a one year period from April 1, 2022 to April 1, 2023. It made $61K and has a combined profit factor of 2.54.
cover_image: images/ef121c5f-d229-443e-a640-733c8fe137de_437x535.png
downloads:
- file: downloads/gdrive/strategy-65__1MJcjIVWymGp39cDuMTX_NXey440ktuL9/Strategy 65.zip
  source: https://drive.google.com/file/d/1MJcjIVWymGp39cDuMTX_NXey440ktuL9/view?usp=share_link
---

# Automated Trading Strategy #65

*This portfolio has a backtested win rate of 91.86% on 639 trades over a one year period from April 1, 2022 to April 1, 2023. It made $61K and has a combined profit factor of 2.54.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-65) · 2023-04-15 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

As a quick reminder, our goal is to find the holy grail of automated trade strategy.

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.

---

![](images/ef121c5f-d229-443e-a640-733c8fe137de_437x535.png)

*Pamphlet from the Dutch tulipomania, printed in 1637*

### Strategy 65

I’ve become mildly obsessed with [Chat GPT](https://chat.openai.com/). If you ask it questions about the market, you’ll get a boilerplate response about how it, as AI, can’t make determinations about the market along with all the obligatory warnings regarding market risk. So, I decided to ask it about something that—on its face—has nothing to do with “the market”, but rather *auction* mechanics.

The futures market is actually a Dutch *auction*; the result of tulip auctions conducted by Dutch traders in the 1600’s. They wanted to buy and sell tulips year round, not just for 3 months of the year, and the futures market was born. For more on the impact of Dutch auctions on price movement in the futures market click [here.](../../ats-research/2021-08-25-what-can-auction-mechanics-and-market/index.md)

So I decided to ask Chat GPT a question about Dutch auctions:

> What is the best strategy to win a Dutch auction?

This was the answer:

*A Dutch auction is a type of auction in which the auctioneer starts with a high asking price and gradually lowers it until a bidder accepts the price. In a Dutch auction, the winner is the first bidder to accept the current price.*

*To increase your chances of winning a Dutch auction, you can consider using the following strategies:*

1. *Research the product: Before the auction starts, do your research on the product you're interested in. Know its market value and set a maximum price that you're willing to pay for it.*
2. ***Wait for the right time:** In a Dutch auction, the price drops as time passes. It's important to wait for the right moment to bid, when the price is in your desired range.*
3. ***Be patient**: In a Dutch auction, it's important to be patient and wait for the price to drop to your desired level. Don't be tempted to bid too early, as you may end up paying more than you need to.*
4. ***Be decisive:** Once the price drops to your desired level, be decisive and make your bid. Remember that the first bidder to accept the current price wins the auction, so don't hesitate or wait too long.*
5. *Set a limit: Set a limit for yourself and stick to it. Don't get carried away and bid beyond your maximum price, as this can lead to overpaying for the product.*

*Overall, the key to winning a Dutch auction is to be well-informed, patient, and strategic.*

I was struck by the answer. It’s a bit general, but it hit on some very important points.

In trading, being **strategic** means developing a trade plan and then **waiting** for the market to come to you. Human nature complicates strategic thinking with FOMO related noise, so many of us use automated trading systems as a way to force some degree of **patience** into the decision making process.

What we’ve found over the years is that there are many barriers to finding a successful automated trading system, i.e. simulation error, alpha decay, bias of one kind or another. The only way to know for certain is to forward test each strategy and note the critical success factors of those strategies that produce the best (most consistent) results, which is what we’re doing in the [Mudder Report](../../the-mudder-report/README.md) on a weekly basis. For Strategy 65 we’ve applied what we’ve learned from the Mudder Report with one of my favorite indicators. We’re also using a new chart type inspired (in part) by Chat GPT.

With Strategy 65, we’re using various strategies learned over the last two years to not only boost profit factor, but increase the win rate. Win rate is one of the most important determinants of success based on our research.

These are the results of Strategy 65 over the time period: April 1, 2022 to April 1, 2023 for equity futures:

![](images/8445ed33-5214-4469-8b51-628ec43baa58_1485x204.png)

The strategy has a profit factor of 2 on 649 trades and a win rate of 60%. It also made $352K for the year, $144K of which came from one NQ contract. NQ also has one of the highest profit factors and win rates at 2.83 and 69%, respectively.

I wanted to boost the win rate even higher so we added a few restrictions. I will explain what those restrictions are in a moment. These were the results:

![](images/fbf9c81d-6b26-4e9b-adb6-8e372a504b8d_1480x217.png)

You’ll notice that net profit has gone down considerably, but the win rate is now at 91.86%. Drawdown has also dropped from $13K to $2,579, and we still have approximately the same number of trades. This is a portfolio with a lower net profit, but a higher win rate, which limits risk.

### Risk: Drawdown Vs. MAE

Let’s take a few minutes to discuss risk. Drawdown is one type of risk. It is the lowest the account balance has ever gone *after hitting a high **and** after all trades are closed*. It does not tell you how low the account balance fell while trades were open. In this way, strategies with high win rates can be deceptive. The only metric that can give you the max drawdown while the trade is open is the max adverse excursion (MAE). Here’s an illustration I created for a previous [post](../../ats-research/2021-09-22-can-we-use-mae-mfa-and-etd-to-improve-949/index.md) explaining how to think about and use MAE, MFE and ETD:

![](images/a7821abd-1574-49d5-bda3-390e07b93670_1896x848.jpg)

Ideally, you want no pullback. This is especially important for those of you applying for funding. Most tests also have an intraday/trade trailing stop, so it’s more important to look at the lowest MAE for a strategy rather than drawdown.

For Strategy 65 (NQ), we have a drawdown of $1,520, but the highest MAE is $1,930. As you can see from the chart below, that happened on 6/15/2022.

![](images/15db81df-c1e9-4fdd-8e94-b448c09f661e_1572x756.png)

You’ll also notice that it’s the worse performing day of the year. In fact, it is one of only three trades with a negative net profit. To be clear, only three of the 129 trades made by the strategy were unprofitable and the average MAE is less than $500.

The implications for this are amazing, especially when it comes to using more than one contract on more than one instrument. For example HO and RB appear to have high win rates as well. I’ve provided the performance results on Strategy 65 for metal, fx, rate, ag and energy futures at the end of this post.

### Strategy 65 Description, Command Structure & Download (C#)

Before I provide a description of the strategy, screenshots of the strategy builder in NT8, and a download, I want to take a moment to explain why I decided to use this new data series.

As stated above, I’m obsessed with Chat GPT. In addition to asking about auction strategy, I also wanted to know what its thoughts were regarding price. In particular, the ability to predict the direction of price. This is the question I asked and the answer that followed:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/4aac4e47-9dcc-4d55-9ede-6b3f405a2fe3_792x577.png)

The answer is deceptively simple. The best metric for determining the number of bidders and sellers in a market is **volume**. So in Strategy 65, we’re combining the power of volume with minute based charts. The results were very promising.

As a quick refresher, a volume bar is based on a specific number of units traded (volume). A bar will continue to develop until the specified volume is reached (we’re using 5,000), and once that level is reached, a new bar will be created. Since bars are based on trade volume rather than time, volume-based charts tend to provide more accurate and meaningful information about the nature of trading activity in a given period of time. What we were trying to do with the elimination of certain time periods, we may be able to do with the use of volume based bars. Click [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?working_with_price_data.htm) for more information about NT8 bar types.

Here’s a gallery of the strategy description in NT8 Strategy Builder. If you need help translating, please let me know. The actual strategy starts on the fourth tab. The first three tabs provide the settings, the data series and the inputs that are used within the strategy.

![Screentshots of strategy builder](images/1d074677-cad5-4451-830f-d123d4d0f48a_836x691.png)

![Screentshots of strategy builder](images/e8f38ce8-a4c7-4b6c-844c-4eb9e232c669_828x674.png)

![Screentshots of strategy builder](images/a121c738-b4d0-4008-8f4a-c3ed563db6d7_827x683.png)

![Screentshots of strategy builder](images/c712d862-4d64-4aee-a961-f90c21c0164f_820x676.png)

![Screentshots of strategy builder](images/99ee985b-e3b7-4ace-a4f2-b5adadf25399_827x678.png)

![Screentshots of strategy builder](images/70c457c5-c7fc-43c8-9cc6-6986b3afa1d4_815x677.png)

![Screentshots of strategy builder](images/0fc84c32-e47c-4b69-8fc3-18bcede93112_822x676.png)

![Screentshots of strategy builder](images/fb2a5c88-3099-4350-8aa5-f639ec131d29_817x669.png)

*Strategy 65 Strategy Builder*

---

These are the actual settings for the Strategy Analyzer, which are included below. **You may want to change from an optimization to a backtest.**

![](images/e0fd7b30-afcb-4bf1-96e4-13d28e7c8597_331x978.png)

![](images/f1146da6-5bd4-41d9-8a80-8bd37ecb265d_327x983.png)

*Settings*

And, these are the parameters you’ll want to use for the first portfolio. The first number in the parameters column is the value you want to run the strategy on in minutes.

![](images/1fe988eb-f457-4091-b98f-a7c7a1bdbb14_1485x204.png)

The results above are for Strategy 65 with an unlimited stop loss and take profit. The only difference between the chart above and the chart below is that in the chart below we’re using a stop loss and take profit of 500 and 20, respectively. These are the results:

![](images/30ed37c7-1341-4dab-a0b0-e39b96a949b8_1480x217.png)

Again, the net profit is lower, but so is your risk.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 65. It takes a high performing strategy and boosts its win rate with a loose stop loss and a tight take profit.

The reason we switched from a range to a minute based data series last year is because range is a difficult calculation for the simulation to handle. As a result, the performance results from the backtest were often very different from actual results (read: Strategy 10). This is my concern for Strategy 65 since we’re using volume bars. Thankfully, the calculation for volume isn’t as complex as range, so the simulation should be able to handle it. We’ll add it the forward test in the coming months as well. If the forward test proves successful, we’ll see if volumetric bars based on order flow can help to improve profit factor/win rate as well.

The hunt continues…

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

---

## **Download Strategy 65 for NinjaTrader 8 (C#):**

## **Click [Here](../../../downloads/gdrive/strategy-65__1MJcjIVWymGp39cDuMTX_NXey440ktuL9/Strategy%2065.zip "source: https://drive.google.com/file/d/1MJcjIVWymGp39cDuMTX_NXey440ktuL9/view?usp=share_link") for Strategy 65 (G-Drive)**

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm). You can also download the platform and use for free (unless trading live) by going to their website: https://ninjatrader.com/.

---

### Additional Backtests on Strategy 65 with a 500/20 Stop Loss/Take Profit

FX Futures

![](images/bf6297b1-629d-4aec-8795-dbce95aa20c0_1530x266.png)

Energy Futures

![](images/9eff6353-1cc4-4567-a9d5-3bc9fa72a4bf_1558x180.png)

Ag Futures

![](images/e41a0a90-091f-4704-89f3-40ae0a26a546_1534x277.png)

Metal Futures

![](images/7a9f1407-d81e-4e6f-9ff8-a9833bcb1cf0_1527x151.png)

Rate Futures

![](images/b1339dc7-0a59-47a7-952b-c78806b1ff71_1557x145.png)

---

💬 [9 comments](comments.md)
