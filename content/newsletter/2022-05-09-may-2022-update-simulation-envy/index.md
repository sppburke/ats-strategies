---
title: 'May 2022 Update - Simulation Envy (Subscribers Only) '
subtitle: Over the last 12 months our top strategies made over $2.8M based on NT8 backtest results
date: '2022-05-09'
updated: '2023-02-10'
url: https://automatedtradingstrategies.substack.com/p/may-2022-update-simulation-envy
slug: may-2022-update-simulation-envy
post_id: 52733146
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2792
comments: 0
reactions: 0
description: Over the last 12 months our top strategies made over $2.8M based on NT8 backtest results
cover_image: images/59b9e810-b79a-472a-af2f-04357d22a87e_979x767.png
---

# May 2022 Update - Simulation Envy (Subscribers Only) 

*Over the last 12 months our top strategies made over $2.8M based on NT8 backtest results*

> [Original post](https://automatedtradingstrategies.substack.com/p/may-2022-update-simulation-envy) · 2022-05-09 · Newsletter · paid subscribers

This update is for subscribers only. Certain parts of this update will be released to everyone shortly.

---

Volatility is great for day trading, but what’s good for day trading isn’t always good for automated trading strategies, especially when the simulation is limited.

Let’s take a minute to digest what I’m saying here. Most traders fall short in the discipline department, which is why we seek the cover of a good automated system, but the discipline we seek comes with concessions. In particular, we must sacrifice our main advantage: our eyes and brain. All we can do is *attempt* to capture what our eyes and brain see within the strategy. And, even if we manage to duplicate what our eyes see to perfection, the ‘brain’ of our automated system is always a few steps behind. The natural conclusion, however hard it is to admit, is that the simulation will never be as good as the original. But, if all you have is a simulation, and you seek to create the holy grail of originals, the simulation must account for the difference between the two or it will be prone to inaccuracies. This is true for both the strategy, which simulates you as trader, and the backtest engine, which simulates the market. Volatility makes this task even more difficult. That is, volatility is indirectly correlated with simulation or backtest accuracy.

For example, one of our earliest observations regarding backtest accuracy was that we needed to manage the difference between historical and actual bar formation. These errors are most pronounced with complex bar formations like Renko and Range that are not dependent on time. So while I may like to use Renko and Range to make entry and exit decisions as a day trader, the simulation has a hard time recreating the bar formation. Perhaps we shouldn’t be using either one.

Volatility also depends on the market you’re trading in and, like any measure of velocity, is largely a function of time. It might seem that the best way to reap the benefits of volatility without being eaten is to use a data series that is not held by the limitations of time. While this is helpful from a day trading perspective, it produces weaker signals if our backtest engine is unable to act on them precisely and/or instantaneously. So, the best way to optimize our hunt is to minimize the impact of volatility by using a minute-based data series across several market instruments.

Before sharing how we did this, as well as the performance update and the scoring system we created to help identify strategies that might be more prone to backtest inaccuracies, let’s take a few steps back to review how we got here.

---

### We are on the hunt…

We are on the hunt for the holy grail of automated trade strategy. We define the holy grail of trade strategy as having the following attributes:

- Profit factor greater than 3
- Annual drawdown less than 3%
- Annual return greater than 500%
- Maximum daily low of -$1,000
- Avg Daily profit greater than $1,000
- Less than 5,000 trades annually
- Greater than 253 trades annually

Every two months I like to look at how our top automated trading strategies are performing and update you on key findings, highlights, takeaways and what’s in the pipeline. This is our **May 2022 update**. You can view past updates here:

- **[March 2022 Update](../2022-03-26-automated-trading-strategies-march/index.md)**
- **[January 2022 Update](../../ats-research/2022-01-19-automated-trading-strategies-january/index.md)**
- **[November 2021 Update](../../ats-research/2021-11-13-automated-trading-strategies-november/index.md)**
- **[September 2021 Update](../../ats-research/2021-09-14-automated-trading-strategies-september/index.md)**
- **[July 2021 Update](../../ats-research/2021-07-21-july-update-our-automated-trading/index.md)**
- **[May 2021 Update](../../ats-research/2021-05-18-automated-trading-strategies-may/index.md)**
- **[March 2021 Update](../../ats-research/2021-03-12-march-6-update-highlights-and-key/index.md)**

It’s been well over a year since we started this. With every update, the data grows richer and our observations more insightful.

We’ve learned a lot over the last two months. The biggest lesson we’ve learned is that the simulation is both friend and foe. In truth, we learned this lesson at the beginning of this journey and I discuss it in the post: [We Found The Holy Grail of Automated Trade Strategy...Then We Lost It](../../ats-research/2021-04-17-i-found-the-holy-grail-of-automated/index.md). It set off a host of alarms about the accuracy of backtests and the limitations of NT7 as a backtest engine. We did a number of things to compensate including upgrading from NT7 to NT8. We also conducted a deep dive into historical bar calculation and determined that it was one of our biggest enemies in this hunt. We digested and adjusted for everything NT8 warned about in terms of backtest accuracy. We updated our metrics and even changed our process. You can read more about exactly what we did [here](../../ats-research/2021-06-25-overfitting-what-is-it-and-what-can/index.md).

After that exercise, we felt like we had a handle on things, particularly the notion of overfitting, which was ultimately a by-product of complexity and the optimization of indicator parameters.

Then, we decided to run some of our strategies on Collective2 and a virtual server located in Chicago. We started off with our best strategy: Strategy 10. It performed horribly. Once again, we halted the subscription to understand why there was such a large discrepancy between our #1 strategy from a backtest perspective and our live results. The issue, upon intense scrutiny, was negative slippage. Ultimately, we found the strategy to be off balance. That is, unlike other strategies that had both positive and negative slippage, Strategy 10 *only* had negative slippage. This is the case even when the strategy is reversed.

Then we slapped a limit order on both sides of the trade for Strategy 10, and the strategy improved, but still only managed to break even.

Lessons learned:

1. Some strategies are more prone to negative slippage than others.
2. Limit orders *can* help improve performance for strategies that are prone to negative slippage.
3. The only way to combat negative slippage is:

   - with a really high profit factor, perhaps even higher than 3.
   - by only focusing on strategies that are not prone to negative slippage

So which strategies are *not prone to negative slippage*? Strategies that:

- make less than 5 trades per day and those trades must be spaced apart
- have a high ‘average time in the market’; the higher the better
- make more than $100 per trade
- have a small discrepancy between backtest results run on standard vs high order fill resolution
- only use one data series, preferably minute or time based

Next, we created a scoring system based on these attributes to tell us when certain strategies might be more prone to negative slippage. The scoring system is referred to as Backtest Risk and is the last column of every strategy in the performance chart below. The higher the backtest risk score, the more prone the strategy is to negative slippage. The best backtest risk score is 0, meaning that there is no backtest risk or risk of negative slippage. Each score was given based on an assessment of the attributes listed above. I've also added a column that provides the average time in the market. In general, the longer the trade is in the market, the lower the backtest risk. By extension, because strategies with a high number of trades tend to have lower trade times, strategies with a high number of trades also tend to be more prone to negative slippage.

Without further ado, here's the most recent update for May 2022 along with the backtest risk score in the last column:

![](images/59b9e810-b79a-472a-af2f-04357d22a87e_979x767.png)

**[For the most recent update and a list of all strategy descriptions click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

What is this telling us about backtest risk?

Strategies 3, 10 and 47 have the highest backtest risk; Strategies 25, 33 and 46 have the lowest.

Again, a low backtest risk score doesn’t make the strategy bad or good, but it lets us know how much we can trust backtest results. A strategy can have a profit factor less than one, and have a low backtest risk score. It can also have a profit factor greater than 2, and have a high backtest risk score. Ideally, you want a high profit factor and a low backtest risk score.

This necessarily changes the front-end attributes of the hunt. I’ll discuss our new attributes in the conclusion. Meanwhile, let’s look at some of the differences from March to May 2022.

The March update set records. Across the board, new highs for max drawdown were set, which is a side effect of the volatility that entered the market and peaked from January to March 2022, but in the March to May time frame we saw a rebound. A few new max drawdown records were hit, but not many. Additionally, almost every strategy made more trades, so the volatility continued, but the risk/reward for being in the market declined. Translation, we paid more in commissions for the opportunity to play, but the risk and reward of playing went down.

Now, let’s not forget the goal of this tracking process. We’re tracking for overall alpha decay which we’re measuring by profit factor. Overall, we’re looking at a deterioration in profit factor from 1.27 to 1.16. We’ve excluded the last strategy from the portfolio average because it has a profit factor over 100.

What’s happening?

We can’t blame this on any one factor. In general, the hunt is riddled with traps and dragons, but there are five main enemies in the dark and scary forest of automated trading:

- **Overfitting** - overfitting is primarily due to optimizations based on indicator parameters. The best way to fight overfitting is to avoid optimizing strategies with indicator parameters.
- **Alpha decay** - alpha decay is reflected in a deteriorating profit factor due to prolonged changes in market structure like market chop and volatility. Over the last year and a half we’ve found a number of things to reduce the risk of alpha decay and I’ll be reviewing those things in a moment.
- **Backtest risk** - backtest risk is due to the limitation of the simulation or backtest engine. The primary concern is data latency, which can cause negative slippage. Over the last year and half, we’ve found a number of things that reduce backtest risk and I’ll be reviewing those things in a moment.
- **Market chop** - market chop is a form of volatility and takes the shape of an interference pattern. Hunting in market chop is like hunting in the desert; it takes a special kind of deftness. Time based strategies tend to eliminate the noise caused by market chop.
- **Elevated volatility** - volatility is caused by faster/erratic price movements, which can also increase backtest risk, which leads to negative slippage. It also increases slippage in live trades. Time based strategies based on five or less contracts tends to reduce the impact of volatility.

Clearly, it’s time for a volte face, especially with regard to the data series and front-end attributes used to find the holy grail. Like Renko, Range is a good visual data series. Personally, I use it for day trading, but historically the calculation presents a challenge for the backtest engine. It also lends itself to the requirement for quick action, which is deadly in automated trading. That is, the simulation’s strengths are not agility or speed, but discipline and calculated decision making. If we are going to use the simulation to find the holy grail, we must acknowledge this and adjust the hunt. The holy grail of automated trade strategy:

- is not the product of optimization
- has a data series based on time, 1 minute or higher
- has an average time in the market for each trade of at least 5 minutes
- the average $ per trade is greater than $100
- has a backtest risk score less than 5
- has a risk management system that uses cumulative net income as a way to determine contract quantity
- never uses more than 5 contracts
- closes at 4pm (EST) every day to avoid initial margin
- uses a limit order on entry and exit

In addition to adjusting the front-end attributes for the holy grail, we also need to **expand our instrument list**. When we started this hunt it was with a very narrow set of variables. We were more concerned about comparing strategy performance than optimizing performance. We simply did not know enough to be strategic about how to optimize performance without overfitting so we focused on what we could control. Now, based on our observations about which strategies have the best backtest accuracy, we can optimize the performance chart for those attributes, i.e. average time in the market, that have been shown to provide the best results.

From a practical perspective, the strategic question is: Is there a way to adjust all of our strategies to fit at least some of the attributes above even if we have to change the market traded to do so? The answer is yes.

Most of our strategies are based on a 36 range data series. We reran all strategies for comparison to see how they performed with a 1, 5, 10, 15, 30, 45, 60 and 120 minute data series on the following futures contracts:

- 6B - British Pound (FX)
- 6E - Euro (FX)
- CL - Crude Oil
- ES - E-Mini S&P 500
- FDAX - DAX
- GC - Gold
- NQ - E-Mini NASDAQ 100
- RTY - E-Mini Russell 2000
- YM - Mini Dow
- ZB - 30 year Bond
- ZN - 10Year Note
- ZS - Soybeans
- ZW - Wheat

We then selected the best performing strategies. These are the results:

![](images/4e6ccdbe-ab98-4546-b556-a976c8dce9f9_1489x733.png)

All strategies with “***” still use a range driven competent within the strategy and we will update those in the July update. Also keep in mind that the Fed just started raising rates this year so we’re seeing more movement in bonds (ZB, ZN). It is likely that we will continue to see this kind of performance from bonds for the next 18 months. I think it’s also safe to say that these strategies do particularly well in times of high volatility which will be around for a at least the next 18 months as well.

On the whole, backtest risk is much lower as expected. Since we’ve switched from range to minute, the average time in the market is longer. Likewise, profit factor is much higher as expected (at 1.40 up from 1.16) and drawdown is much lower (at 6.90% up from 12.12%). Keep in mind, we cherry-picked the highest performing strategies so the real test will be the July 2022 update.

If we look at the profit factor by average across strategies and instruments, GC (Strategy 47) is the highest performer, followed by ZN and ZB.

![](images/2cf4c3c6-43ec-4c10-a9ce-2b17a3706394_1200x742.png)

If we look at the profit factor by sum across strategies and instruments, FDAX is the highest performer, followed by NQ and ZB.

![](images/6d98f7a9-547b-47c3-b457-dfe6700035cd_1200x742.png)

From a profit per trade perspective, FDAX also performs better.

![](images/d7884d80-6da7-417c-a814-d5564c318369_1200x742.png)

**Next steps:** We’ve got a much lower trade count with this new portfolio, but the use of multiple contracts gives us the ability to trade several contracts on the same account, which is exactly what we’re going to do. The goal is to start trading the following strategies next week, however, we haven’t decided how it will be done.

![](images/8e444807-6880-420a-8242-11398f1e7db0_277x162.png)

### Conclusion

> "*Doctor Noonian Soong, my friend, happens to have been Earth's foremost robotics scientist.*"
>
> – **Geordi La Forge** to Data, 2364 ("[Datalore](https://memory-alpha.fandom.com/wiki/Datalore_(episode))")

My favorite show to watch as a teenager was Star Trek Next Generations. I would come home and watch two shows. This was pre-Internet so timing was important. I had to be in front of the TV by 4pm (with a toasted bagel and grape jelly in hand) to see both episodes.

My favorite episodes were about Data, the fifth attempt by Noonian Soong and his wife Julia to create an android with advanced artificial intelligence. Each android they created suffered from, and was driven by, a kind of simulation envy.

B-4, as the name implies, came before Data. He was the third attempt. Lore was the fourth attempt. Lore showed advanced cognitive abilities, but had flawed ethical programming. That is, the calculations for being moral were too difficult to duplicate. Data, after a learning period, was advanced at both cognition *and* ethics, but only at the expense of emotion. Finally, the machine attempted to create a machine—Data created his own child. Her name was Lol. Like his predecessor and brother Lore, Lol was unable to deal with emotion and her positronic brain collapsed. In the end, Data finds the ultimate success in the acknowledgment of his own strengths and weaknesses.

The more we learn about the limitations of our hunt, the more we can define our search to fit those limitations. We can create a model that has the discipline we crave within a predefined set of metrics that have been shown to produce better live results. That’s what we’re doing with this new set of strategies. We’ve optimized our strategies to suit the advantages of the simulation and as we begin to incorporate this new set of attributes into the formulation process it should help to create our best strategies yet. I’m truly excited about what’s in the pipeline.

---

###
