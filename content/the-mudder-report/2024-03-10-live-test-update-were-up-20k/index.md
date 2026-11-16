---
title: 'Live Test Update: We''re Up $20K!'
subtitle: 'Starting Account Value: $10K, Current Account Value: $30K.'
date: '2024-03-10'
updated: '2024-03-18'
url: https://automatedtradingstrategies.substack.com/p/live-test-update-were-up-20k
slug: live-test-update-were-up-20k
post_id: 142302661
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
tags:
- simulation
wordcount: 3317
comments: 0
reactions: 4
description: 'Starting Account Value: $10K, Current Account Value: $30K.'
cover_image: images/371e9032-9f15-484e-9e85-1b41408e88ec_2643x1379.png
downloads:
- file: downloads/gsheet/forward-test-update-3-7-2024-subscriber-only__1jUrDBdky73N2osysc7dNijDInU7cDjefyYcjI-3Xqbk/Forward Test Update 3_7_2024_Subscriber Only.xlsx
  source: https://docs.google.com/spreadsheets/d/1jUrDBdky73N2osysc7dNijDInU7cDjefyYcjI-3Xqbk/edit?usp=sharing
---

# Live Test Update: We're Up $20K!

*Starting Account Value: $10K, Current Account Value: $30K.*

> [Original post](https://automatedtradingstrategies.substack.com/p/live-test-update-were-up-20k) · 2024-03-10 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

We haven’t found the holy grail of automated trade strategy yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and the most recent performance chart from the backtest.

**[Click here to read FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

---

Yes! We made it to the first milestone in the Live Test: we’re up $20K to a total account value of $30K! We haven’t reached our goal of $60K, but we’re closer than we were a few weeks ago.

![](images/371e9032-9f15-484e-9e85-1b41408e88ec_2643x1379.png)

*Photo by Miguel Bruna*

ATS started with a simple nine strategy backtest published in January of 2021. Those backtests led to better strategies that were used to create the **ATS Simulated Forward Test.** The ATS Simulated Forward Test was started in January of 2023, and the forward test is being used to inform the current **ATS Live Test**, which started at the end of January, 2024.

Today, I’m going to give you an update on both the ATS Simulated Forward Test and the ATS Live Test.

In the [last update](../../newsletter/2024-02-26-ats-live-test-update-2/index.md) for the Live Test the account value was up $8,500, for a total of $18,500. Even though the test officially started at the end of January, it didn’t take any trades until February 20th. Today, the total gain on the Live Test portfolio is 20K.

I’m surprised we got here so fast, especially because it feels like I’ve **made so many mistakes**. I probably shouldn’t admit that, but I suppose that’s the advantage of automation. It cripples my ability to react in the moment, which requires a great deal more planning and forethought. If I can’t dodge bullets, I must develop ways to avoid them altogether because on the off chance that I do find myself in the line of fire, a shield is my only weapon. With that in mind, it’s hard to proceed in the same way that I would if this were a manual hunt. We’re taking a completely different route through the ‘dark and scary forest’ of trading and it’s unveiling itself to me on a daily basis.

- On Day 8 — I was down $2,500 on the day; the account level stop was hit.
- On Day 9 — Tuesday of last week, I woke up to a down market and I just ***knew*** the Live Test account value would be down as well, but I was *saved* by a core strategy. I ended the day up $6,500.
- On Day 10 — I went to sleep with a negative account value, but when I woke up I felt like this guy:

[▶ YouTube video (tmObuXi5dv0)](https://www.youtube.com/watch?v=tmObuXi5dv0)

I can’t watch that enough! I’m going to order a shirt that has ‘ATS’ on the front so I can do this when we hit our end goal.

I’ve learned a lot over the last few weeks and I’m going to use this post to document and share some of the lessons learned. I’m also going to:

- show you an updated performance chart of the forward test (NQ portfolio is up $430K from January 1, 2023 to March 7, 2024),
- provide a quick overview on the difference between core and non-core strategies; and,
- give you a framework for selecting which strategies to enable and how much capital to assign to them.

Let’s get started…

### What Is The Holy Grail of Automated Trading Strategies?

Before showing you the best performing strategies in the ATS Forward Test, I want to follow-up with your answers to a survey question in the last Mudder Report. The question was: ***What do you think the holy grail is?***

- 36% of you said that **“it does not exist”**
- 8% of you said that “it is a scalping strategy”
- 12% of you said that it is a “strategy based on chaos theory”
- 8% of you said that is is a “machine learning based strategy”; and,
- 36% of you said that it was **“a moving target of multiple algos”.**

Clearly, the bulk of you think the holy grail either ‘does not exist’ or is ‘a moving target of multiple strategies’. It’s important to note that these two answers are not mutually exclusive, but if you fall into the latter group, you’re going to love this post because I’m going to give you a framework for a strategy selection process. The first thing we need to talk about is the difference between core and non-core strategies.

### Core Vs Non-Core Strategies

If you’ve ever used automated systems to trade live, you know that there are two types of systems (in general)—high risk, high net income strategies, and low risk, low net income strategies. The former is characterized by a high frequency trade count, the latter is low frequency. No doubt the holy grail is an amalgamation of the two, but when using a portfolio of strategies to create the holy grail we need to develop a way to blend both groups. That’s what I’ve been trying to figure out over the last two months and I can’t say that I’ve done it, but I’m certainly getting closer to the mark.

The first group of strategies I refer to as ‘core’; the second group is non-core — easy enough. These definitions could change over time, but in general, the main attributes are a function of return and risk, like every other valuation metric. The hard part is figuring how to value the cash flows. What is the true “cost” of running a strategy? If the cost of capital is a function of risk, how can it be applied to cash flows or ‘strategy earnings’ to get a better understanding of how to rank or value different strategies in a portfolio. This ranking becomes important when trying to decide how much capital to allocate to each strategy.

In general, there are four main attributes or variables when thinking about how to categorize a strategy: net profit, trade count, MAE (intra-trade drawdown), and profit factor. Core strategies tend to have a lower trade count and a lower net profit, which is why I’m using non-core to help boost net profit. Here’s a way to think about where core and non-core strategies fall in relation to net profit and trade count.

![](images/988609bb-4d23-46fd-80f8-4a81b93beecf_1780x829.png)

*Net Profit Vs. Trade Count*

In general, non-core strategies have a higher intra-trade drawdown than core strategies. Core strategies also tend to have a higher profit factor than non-core strategies. Here’s a way to think about non-core and core strategies in relation to intra-trade drawdown and profit factor.

![](images/4c2cd931-4484-4ab6-8a41-8b6694e0b99a_1836x894.png)

*MAE Vs. Profit Factor*

In summary:

- Core strategies are as close to the holy grail as you can get. They have a high profit factor, low drawdown, and low trade count, but tend to cycle through alpha. The goal is to have 10 to 15 core strategies, but until we get there, the best way to grow account value is with non-core strategies
- Non-core strategies have a higher degree of risk, with a higher drawdown, but they tend to have a much higher trade count and net profit.

The selection process for core strategies is rather clear. These are our best strategies: they may not trade often, but when they do trade, I want to allocate more capital than I would to riskier or non-core strategies. The way forward for non-core strategies is less clear so I’ve had to develop a way to think about a way to assign a relative valuation to each strategy. I’m going to share that framework with you, but before going any further, I want to take a minute to review the forward test.

### ATS Forward Test Update

![person at peak of mountain carrying red backpack](images/photo-1476297820623-03984cf5cdbb-8161d1dcb6.jpg)

*Photo by [Danka & Peter](https://unsplash.com/@dankapeter) on [Unsplash](https://unsplash.com)*

We made it to our first milestone in the Live Test, but we’re only half way there. We’ll camp here for a moment as we head into contract expiration next week ([triple witching](https://www.nyse.com/publicdocs/ICE_NYSE_2024_Yearly_Trading_Calendar.pdf) on Friday) and head out again on March 18th.

The next milestone is $45K and the hunt is officially *over* at $60K or June 24, whichever one comes sooner. The good news is that we’ve learned a lot and I’m going to do what I can to apply that knowledge to the rest of the Live Test. Hopefully, it will make the next summit easier to reach.

With that said, I think it’s time to get into the results of the forward test. I’ll use that to show how I selected which strategies to trade in the live test.

The forward test was started in January of 2023 so the following results are from January 2023 through March 7, 2024. Not all strategies were started at the same time and some are not in use today. The following chart provides you with the NQ-only forward test results.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/76d32cee-de00-4ae8-927d-86d4467e0486_987x1722.png)

I’ve also provided a spreadsheet (at the bottom of this post) that gives you three different views of the forward test:

- **First Tab**: Total Forward Test
- **Second Tab:** Total Forward Test_NQ Only
- **Third Tab**: 2024 Forward Test_ NQ Only

The third tab also has a framework that I’ve been using to value, rank, and select strategies in the non-core portfolio. I look at all three of these tabs when deciding on which strategies to run.

#### How To Value Automated Trading Strategies

In trying to figure out the best way to value strategies, I’m forced to go back to my IB days. When I first started my career, I was a lowly analyst in a class of 400 at JP Morgan. Companies like Yahoo and Google were posting losses and everyone wanted to be the first to come up with a way to value them. I, like most on Wall Street at the time, was taught by the KING of valuation: [Aswath Damodaran](https://substack.com/@aswathdamodaran), who is also the writer of the Substack Newsletter [Musings on Markets](https://aswathdamodaran.substack.com/).

Everyone knew Internet companies were valuable, but conventional models like DCF, CAPM and DDM were not working. Unconventional models (read: models that didn’t rely on cash flow) were used to help solve the problem. I’m having to do the same with non-core strategies. What I’ve come up with is a kind of ranking system to help assign value based on one measure of return and two measures of risk.

Let me preface this by saying that I am no Aswath Damodaran. I’m on the ground crawling through some very difficult spaces and the following is a tool that I was able to MacGyver out of my limited knowledge of valuation. I’ve found the chart I’m about to share with you to be useful, but it could also be complete nonsense. Only time will tell.

The primary metrics I’m looking at are:

- Earnings per trade (EPT): Net Income per trade
- Strategy Price tag: Intra-day drawdown / EPT
- Risk Adjusted EPT: EPT / (1 + Trade Duration)
- Risk adjusted Strategy Price Tag: Intra-day drawdown / Risk Adjusted EPT

EPT is the best way to quantify the value of the strategy from a cash flow perspective, but it does not take the intra-day drawdown into consideration. One way to do this is to obtain a relative value of each strategy by dividing Max MAE by the EPT. Much like a P/E ratio, the higher the number, the higher the price tag. Every strategy is a pair of your favorite jeans; the price tag is used to find the best price. The lower the price, the better the deal.

You could stop here, but there’s another factor to consider other than MAE—trade duration. I cherish those strategies that get in and out of a trade quickly because they pose less risk. If we set trade duration to a fraction of 24 hours, we can use it in the same way that analysts use the cost of capital, which makes sense because trade duration is a cost on the portfolio. The longer the duration, the higher the cost, so we’re going to use that as a lever to adjust the price tag by discounting/handicapping the EPT based on the average trade duration. The greater the trade duration, the higher the discount. The new risk-adjusted price tag takes this into consideration and actually changes the ranking for some strategies.

![](images/2f1b7295-f07b-459a-af91-6b690b159327_2230x615.png)

*Tab 3, [ATS Forward Test Results](../../../downloads/gsheet/forward-test-update-3-7-2024-subscriber-only__1jUrDBdky73N2osysc7dNijDInU7cDjefyYcjI-3Xqbk/Forward%20Test%20Update%203_7_2024_Subscriber%20Only.xlsx "source: https://docs.google.com/spreadsheets/d/1jUrDBdky73N2osysc7dNijDInU7cDjefyYcjI-3Xqbk/edit?usp=sharing").*

Coming in at #1 is AI Strategy #6. This strategy provides the highest value based on its risk/reward profile. What makes this strategy so attractive? It has the lowest max MAE, the 6th highest earnings per trade, and the second lowest average trade duration. I can then use this ranking to assign a contract quantity. In the same way that we want to assign more capital to strategies with a [stronger signal](../../README.md), we also want to assign more capital to strategies with a stronger risk/reward profile. This is why core strategies have higher capital allocations over ***all*** non-core strategies.

The worst performing strategy from a risk/reward perspective is AI Strategy #18. Remember, the risk-adjusted price tag is giving you a relative value. In the absence of a market based relative value, as is the case for the price to earnings ratio, we’re using average trade duration and MAE to establish relativity.

All other things equal, the price tag is telling you how much each strategy “costs” to trade. The higher the price tag, the worse it is. Who wants to pay **more** for the same dollar of earnings? AI Strategy #18 has the highest rank because it has the highest risk adjusted price tag. It has the highest risk adjusted price tag, because it has the lowest Risk Adjusted EPT. Strategy AI #15 actually had the lowest EPT before the risk adjustment, but then it outflanked AI Strategy #18 because its trades are in the market for a **much** **shorter** period of time.

This is the framework I’ll be using for the next phase of the live test. I’ll also be using MNQ rather than NQ for these strategies as a way to minimize risk. **So I’ll be using NQ with core strategies and MNQ for non-core strategies.**

#### Additional Research

There are other ways to think about building out this model. For example, you could use Average MAE instead of Max to avoid outliers. You could also assign weights to other risk factors in addition to ‘average trade time’ for a kind of weighted average cost of capital (WACC) on automated trading strategy cash flows.

I’m also looking at some other ways of **reducing risk for non-core strategies**, i.e., limiting the session window. The following chart is from an [article](https://www.nasdaq.com/articles/like-night-and-day) that suggests limiting the session window to night only trades might improve returns (thank you Kevin).

![](images/bb4442b3-82ce-4bec-9df6-1f8b50392352_2180x1419.png)

The blue line is overnight returns; the orange line is intra-day returns; the green line is a buy and hold SPY strategy and the blue dotted line is overnight with transaction costs, which is still higher than intra-day returns. Clearly, the blue line is the winner. I’m looking at ways to see if we can take advantage of this day/overnight cycle.

I’m also looking at adding limit orders equal to average MAE as a way to reduce risk, and only trading when the strategy hits an average cumulative max drawdown. Other ideas include identifying VIX divergence and chop/trending cycles as signs for a technical move.

#### Election Day Strategy Update & The Technical Market

I also wanted to provide a quick update on [Strategy 73](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md), the election day strategy. It hasn’t changed since the last update because this strategy does not go long again until April 1. If this is right, however, it also means that we’ll be in a super-cycle come April, which bodes well for the Live Test.

So far results are positive across the board.

The election day strategy is largely based on the notion that the market goes up in election years due to massive spending, and it does so in cycles. If you read Strategy 73, you’ll get a better understanding for what those cycles are.

From a technical perspective, this is how far we’ve come since the end of December:

![](images/0590bddc-5d00-4e2f-ba4f-9fea49fbd75e_3602x2070.png)

*NQ Futures, Daily Chart*

I expect the trend to continue up, especially after Powell came out last week and essentially committed to several rate hikes this year. I watched most of the testimony, and I may have missed it, but not one of those shameless politicians in the Senate asked what Powell thought about the fact that both CPI and PPI were higher, while core PCE was unchanged. Can someone circle that square for me?

Either way, Powell’s put himself in an interesting predicament; he now has to argue that inflation is going down when anyone with a brain can see that it’s not. Every asset I own, even those purchased as a hedge against inflation, have gone up in value and continues to do so. Is it even possible to be in a hyper-bull market—in an election year no less—without inflation? And what happens if CPI and PPI continue up while PCE trends flat to down?

One thing is certain, PCE has been named ‘belle of the ball’. Dry powder was said to be **$3.9 trillion** at the end of 2023; and it all hinges on this number.

What a great year for trading!

Traders make money on the way up or down and I think this year will be full of opportunities to take advantage of the mental gymnastics and wordplay to come.

### Housekeeping

I’m slowly working through a list of concerns/action items for the Live Test:

- Conflicting signals: I have someone researching ways to avoid conflicting signals due to the use of only one instrument (NQ), ie, using other instruments, connecting each exit signal to a specific entry signal, etc.
- Account Level Stop Loss: I’m wondering if we should stay at 25% or reduce as account size grows?
- Account Level Take Profit/Trailing Stop: If we have a SL should we also have an account level take profit? I employed a take profit to the account last week that capped the account at $30K, but we could have made more had I attached it to a trailing stop.
- Afternoon trading: A shining star has emerged in the core group. I will tell you what the strategy is at the end of the Live Test. When I took a closer look at the strategy I noticed that it only makes trades from 1 am to 11 am. Perhaps this should be the time interval for all strategies?
- Capital allocation: Is there a better way to allocate funds?

If you have any feedback/thoughts on these concerns, I’d like to hear them.

#### What’s Next?

- Triple witching is next week so I’ll be using that time to re-balance/re-optimize the Q1 2024 Backtest and Forward Test. I’ll be adding ES, MNQ and MES to the mix. I’ll also be using two different sources of data for the backtest so we’ll be able to compare the two.
- I might trade on the Live Test on Monday and Tuesday, but no trades for sure on Wednesday, Thursday and Friday. The last day of the Q1 2024 ATS Forward test is Tuesday.
- No trades will be taken on Mar 20 (FOMC rate action).
- The Q2 2024 Update is coming out soon so we can update the forward test.
- Strategy 81: TBP March 15

Please let me know if you have any questions/feedback/suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com

### Click here for forward test results:

**[ATS Forward Test Results](../../../downloads/gsheet/forward-test-update-3-7-2024-subscriber-only__1jUrDBdky73N2osysc7dNijDInU7cDjefyYcjI-3Xqbk/Forward%20Test%20Update%203_7_2024_Subscriber%20Only.xlsx "source: https://docs.google.com/spreadsheets/d/1jUrDBdky73N2osysc7dNijDInU7cDjefyYcjI-3Xqbk/edit?usp=sharing")**

- **First Tab**: Total Forward Test
- **Second Tab:** Total Forward Test_NQ Only
- **Third Tab**: 2024 Forward Test_ NQ Only
