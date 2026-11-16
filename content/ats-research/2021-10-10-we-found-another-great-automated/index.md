---
title: 'Our Second Favorite Automated Indicator  '
subtitle: 'How Do I Know If Your Trading Strategies Will Perform Well Over Time: Part 2'
date: '2021-10-10'
updated: '2021-10-10'
url: https://automatedtradingstrategies.substack.com/p/we-found-another-great-automated
slug: we-found-another-great-automated
post_id: 40308236
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1217
comments: 0
reactions: 0
description: 'This is a subscriber-only post. It is meant to accompany the post: How Do I Know If Your Trading Strategies Will Perform Well Over Time?, which reviews several ‘validation methods’ used to assess the performance of optimized strategies. As the post explains, we’ve decided to stay away from optimized strategies because they don’t perform well over time, but we did wonder if the issue of over-fitting could be resolved with an auto-optimizing indicator that made intra-day updates to the parameters of the strategy. Perhaps at the heart of the holy grail of automated trade strategy was an indicator that optimized itself automatically — not at the end of the trading day, but at the close of the previous bar on a one minute chart.'
cover_image: images/3419dbd7-6c13-4a69-ae81-1dbd26660cc0_383x992.jpg
---

# Our Second Favorite Automated Indicator  

*How Do I Know If Your Trading Strategies Will Perform Well Over Time: Part 2*

> [Original post](https://automatedtradingstrategies.substack.com/p/we-found-another-great-automated) · 2021-10-10 · ATS Research · paid subscribers

This is a subscriber-only post. It is meant to accompany the post: *[How Do I Know If Your Trading Strategies Will Perform Well Over Time](../2021-10-10-how-can-you-tell-if-a-trading-strategy/index.md)*[?](../2021-10-10-how-can-you-tell-if-a-trading-strategy/index.md), which reviews several ‘validation methods’ used to assess the performance of optimized strategies. As the post explains, we’ve decided to stay away from optimized strategies because they don’t perform well over time, but we did wonder if the issue of over-fitting could be resolved with an auto-optimizing indicator that made intra-day updates to the parameters of the strategy. Perhaps at the heart of the holy grail of automated trade strategy was an indicator that optimized itself automatically — not at the end of the trading day, but at the close of the previous bar on a one minute chart.

Thankfully, the folks at TradingCoders have already built an auto-optimizing indicator so we requested a free trial (you can as well). The return email was quick. It was an easy process to install. That said, due to the limitations of Ninjatrader’s backtest model, it was not possible to use the auto-optimizer on an indicator for use within a strategy, so we were unable to run a backtest. Still, we took some time to see if this auto-indicator was worth investigating for use with manual trading.

### How Does The Indicator Work

Here’s a screenshot of how the indicator works. It’s arranged in the following order:

- ParabolicSAR
- ZScore
- MACD
- Stochastics
- RSI

![](images/3419dbd7-6c13-4a69-ae81-1dbd26660cc0_383x992.jpg)

You don’t need all 5 indicators going at the same time. We’ve set it up like this for illustration. **We found that the stochastic indicator routinely had the highest edge ratio, which is the metric TradingCoders uses to optimize the indicator’s parameters.**

Each indicator is optimized based on the performance of the edge ratio. Blue and pink arrows are then used to tell you when you should enter/exit the trade.

How do they calculate the edge ratio? This is the answer posted on their website:

> *First we find the **M**aximum **F**avorable **E**xcursion, which is how far price went in the signal direction.*
>
> *Next we find the **M**aximum **A**dverse **E**xcursion, which is how far price went against the signal.*

Then they take the average of MFE/MAE.

The edge ratio, also known as the e-ratio, is used by TradingCoders as **a measure of profitability** for a particular trade. You can also take the average of these over the life of a strategy for a ‘strategy edge ratio’. For an overview of MFE and MAE statistics on our strategies, click [here](../2021-09-22-can-we-use-mae-mfa-and-etd-to-improve/index.md).

According to the TradingCoders website:

> *Any value greater than 1.0 means that price is moving more in the signal's direction than against it. Higher values are better - at least 2 would be good, showing that price moves twice as far in your favour than against you. 3 or higher would be awesome.*

Keep that last sentence in the back of your head - ‘***3 or higher would be awesome***’.

We first explored the concepts of MFE and MAE in the post: [Can We Use MAE, MFE & ETD To Improve Automated Trade Strategy Performance?](../2021-09-22-can-we-use-mae-mfa-and-etd-to-improve-949/index.md) In addition to MFE and MAE, we also looked at their cousin ETD (end trade drawdown), or the amount the trade pulled back from the MFE before exiting. **The edge ratio, the ratio that TradingCoders uses as a measure of profitability, does not take ETD into account when optimizing the trade.**

Here’s a diagram to help explain the difference between MFE, MAE and ETD:

![](images/5d6490ea-db1b-4c7f-bca4-78f301cb2b11_1896x848.jpg)

As much as we like this indicator, and believe it to be **one of the best auto-indicators available on the market,** and certainly worthy of giving a try yourself, it has limitations and the creators of the indicator said as much when I inquired about a free-trial. They warned me that this was not a strategy, and by god they were right. **But, it** ***is*** **a good way to find entry opportunities.** I’m going to take a few minutes now to explain why that is.

### The Edge Ratio: An Example

As explained above, the edge ratio does not take into account how far the price pulled back from the high of the trade (ETD). So, a trade could have an edge ratio of 3, meaning it went in the signal direction 3x more than it went against it, but the trade could still be unprofitable if it doesn’t exit above the entry price.

For example, a trade signal tells you to buy 1 contract at a price of $10. The price of the contract goes down $3 to $7, and then up $12 to $19 before exiting at $8. The MAE (max downturn from $10 to $7) is $3 and the MFE (max upward movement from $10 to $19) is $9. The edge ratio is calculated as MFE / MAE or $9 divided by $3, which is 3x. Therefore, the edge ratio is 3x, suggesting that this is a high profitability (considered ‘awesome’ by TradingCoders) trade, but the exit signal doesn’t trigger until the price dropped from $19 to $8.

So, the path of this trade resulted in a loss of $2 from your starting price of $10. That’s why it’s important to look at ETD or end trade drawdown as well when determining profitability of a trade.

For our purposes, the better way to optimize an indicator would be the cumulative profit or profit factor of the indicator over the last ‘n’ periods. If you really want to keep it trade focused, however, you could use MFA and MAE, but you’d need to subtract ETD from MFE to get to the numerator. In other words, instead of:

**Edge Ratio** = MFE / MAE

*we would use,*

**Revised Edge Ratio** = MFE - ETD / MAE

In our example the variables are:

MAE = $3

MFE = $9

ETD = $11

So let’s calculate the Edge Ratio and the Revised Edge Ratio using these variables:

Edge Ratio = MFE / MAE = $9 / $3 = **3x**

Revised Edge Ratio = MFE - ETD / MAE = ($9 - $11) / $3 = -$2 / $3 = **-.67x**

Clearly, this is not a profitable trade. That is, **the Edge Ratio is a good measure of** ***potential*** **profitability not** ***actual*** **profitability.**

### So What?

TradingCoders has a great product. The most important thing to understand about their product, especially if you’re looking for automated trading strategies, is that it is not a strategy. The metric used for evaluating profitability (edge ratio) only values the potential for the trade to be profitable, which is exactly the kind of information you want if you’re on the hunt for good trade set up that you are also going to use stop loss and take profit orders with.

We *could* use this tool, but it would need customization. If there’s a way to adjust the optimizing metric to profit factor, cumulative net profit, or even our revised version of the edge ratio, it might be more useful in our efforts. We are considering the purchase of a customized strategy with this ability.

Even without the customization, this is still our second favorite automated indicator (click [here](../../newsletter/2021-08-24-our-favorite-automated-indicator/index.md) for our favorite). We do highly recommend trying this indicator out for yourself if you’re looking for something that can help with identifying opportunities for **manual entry points.** I believe the free-trial is for 7 days, so you can see for yourself.

The web address is: https://www.tradingcoders.com/auto-optimizing-indicators
