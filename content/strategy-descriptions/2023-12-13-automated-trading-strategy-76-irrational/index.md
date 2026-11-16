---
title: 'Automated Trading Strategy #76: Irrational Cycles & Patterns of Human Behavior '
subtitle: Part II (Update)
date: '2023-12-13'
updated: '2023-12-13'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-76-irrational
slug: automated-trading-strategy-76-irrational
post_id: 139765866
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- '76'
- human behavior
strategies:
- '76'
wordcount: 2925
comments: 0
reactions: 1
description: Part II (Update)
cover_image: images/2feed576-f207-48be-b26a-c847afbbc95b_380x351.jpg
downloads:
- file: downloads/gdrive/netchangeindicator-3__16ofASfxTvjkydB0YF6zEuxZs4XoLbimA/NetChangeIndicator(3).zip
  source: https://drive.google.com/file/d/16ofASfxTvjkydB0YF6zEuxZs4XoLbimA/view?usp=sharing
- file: downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/Strategy 76.zip
  source: https://drive.google.com/file/d/1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/view?usp=sharing
---

# Automated Trading Strategy #76: Irrational Cycles & Patterns of Human Behavior 

*Part II (Update)*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-76-irrational) · 2023-12-13 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

> ---
>
> **Update: Material changes have been made to download instructions and Ninjatrader Strategy Builder screenshots.**

This is Part II of a two part post introducing Strategy 76.

In [Part I](../2023-12-11-automated-trading-strategy-76-part/index.md), we looked at the type of trading behavior the quant fund Renaissance Technologies looks for to find opportunities in the market.

In Part II, we’ll look at what causes that behavior, why it happens and how to spot it in yourself to improve your trading (both manual and automated). We’ll also look at how to use what we learned from Renaissance to create Strategy 76.

Let’s get started…

### Cycles & Patterns of Human Behavior: Are You Prioritizing Certainty Over Price?

![](images/2feed576-f207-48be-b26a-c847afbbc95b_380x351.jpg)

*Art by Jade Taylor*

In [Strategy 76 Part I](../2023-12-11-automated-trading-strategy-76-part/index.md), we learned about the strategy behind the quant fund Renaissance Technologies. We learned that the ‘secret sauce’ comes down to identifying irrational cycles and patterns in human behavior. One way to study these irrational cycles is by observing the bidding behavior in a Dutch auction.

There’s a surprising degree of literature on the subject of Dutch auctions. Most papers are geared toward coming up with ways to optimize price, not profit. In other words, most are from the perspective of the broker or seller, not the bidder. Conclusions about the nature of the bidder’s internal reward system like the ones found in the journal paper: [Going, going, gone: competitive decision-making in Dutch auctions](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#Sec1) are rare and give a great deal of insight into the behaviors that drive markets. The paper was published by [Cognitive Research: Principles and Implications](https://cognitiveresearchjournal.springeropen.com/) and is a collaboration between universities located in both Australia and the United States.

What is a Dutch Auction? According to the paper:

> > A *Dutch auction* is a **descending** price auction where an item begins at a set maximum price. The price is gradually lowered over a fixed period of time until a bid is placed that guarantees the bidder the purchase of the item at the current price (Thomas [2012](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR32)).

The NQ futures market is essentially two Dutch auctions (buy/sell) working against each other to find a ‘price’ so studies on Dutch auctions are a great place to gain insights on trading behavior.

Why is that?

Much like the market for standard securities, a Dutch auction creates a cascade of decision making that has been studied to the point of exhaustion by those in the business of making markets.

What *is* the decision framework of a Dutch auction? Here’s an explanation from the paper.

> > Decision-making behaviour in a Dutch auction requires participants to balance the speed of response (i.e. time of bid) with the consequence of that response (i.e. price). Bidding earlier at a price equal to or greater than the value of the item **increases the probability of winning but also of overpaying for the item**, which would result in no resale profit (Vickrey [1961](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR37)). On the other hand, the longer a bidder delays in placing a bid the higher the likelihood the bidder increases their profit on resale, but the risk of losing to a competitor also increases. The way in which a bidder trades-off between **the certainty of winning and the price they pay** is the key to developing a bidding strategy within a Dutch auction (Easley et al. [2010](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR9)) and makes for an ideal context for the study of competitive decision making.

To be clear, you are the bidder. In games of probability, **the primary reason for failure is poor decision making, which leads to more poor decision making, which leads to more poor decision making**. Based on the literary review above, the longer the bidder delays in placing a bid, the higher the likelihood the bidder increases their profit. This is an important point, so I’m going to say it again: **the longer the bidder delays in placing a bid, the higher the likelihood the bidder increases their profit.** This is one reason I like to study the market for at least an hour before making a trade. If possible, I will also conduct a market replay of the night session.

So there you have it. That’s the answer. The best way to increase your profitability is to simply wait for the perfect trade to come along. We all know that’s easier said than done. It is the cognitive struggle that all traders experience. Whether they know it or not, fears exact a toll in the form of poor decision making. Some people are willing to pay a premium to reduce the effect of this fear. It’s important to be clear about this: **this person is now prioritizing the reduction of fears over making a profit**. That is, there is a known trade-off that human beings make between certainty and value, even if that certainty increases the probability of a bad trade. Here’s another excerpt from the paper:

> To gain certainty in the context of a Dutch auction, a winning bid must be placed earlier and at a higher price. Ample evidence suggests people prefer certainty over uncertainty in a variety of conditions (e.g. Kahneman and Tversky [1979](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR15), [2013](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR16)).

Again, this is telling us that there are people that (whether knowingly or not) would rather pull the trigger now than wait for the better price. In other words, some traders will overbid to avoid the emotional state caused by missing out on a trade, which only increases the odds of a loss.

Do you recognize this behavior in yourself? I do. It happens to all of us. I once sat next to a trader that made the highest bid for EUR ever marked. He said he couldn’t help it.

Instead of scaling into a position to reduce risk, you are scaling to assuage your fear of missing out. Do you feel worse when you lose money on a trade or a trade that you waited for and lost money on? If so, are you willing to pay money to even out that pain? Do you fear the loss of profit or the missed opportunity more? If so, you are not alone. According to the paper:

> Certainty matters; bidders may prioritise certainty of winning in an attempt to avoid the negative emotional state caused by losing. Adam et al. ([2012](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR2)) found participants felt the loss of a Dutch auction more strongly than a win, and suggested participants were better able to cognitively prepare for the win, as, in placing a bid, they expected certainty in obtaining the item. A loss, on the other hand, was unexpected causing a **greater emotional response.**

In a nutshell, some of us are more concerned with certainty than profit. Some traders will even neglect optimal bidding strategy to save time.

> If a bidder prioritises time, they may place an earlier bid. This would result in a higher price but at the same time (pardon the pun) also enables bidders to save time in auction participation. Lucking-Reiley ([1999](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR25)) proposed that bidders may neglect optimal bidding strategy and save time by terminating auctions prematurely

Wow. That’s a hard circle to square. But, I can see these behaviors in my own trading. I take manual trades personally — it’s me against the market, whereas automated trading is a system against a system. There’s less emotion. This is due to a perceived notion of lowered competition. According to the paper:

> With the increased certainty of winning in Dutch auctions, there also comes an increased risk of an immediate and certain *loss* to another competitor. This risk may have a range of effects on how bidders determine the trade-off between certainty and price. Ku et al. ([2005](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR19)) proposed that the level of perceived competition could result in an intense emotional state of *competitive arousal* which reduces an individual’s ability to think clearly and increases risk-taking behaviours.

This is akin to what poker players refer to as “tilt”. Poker players have a similar decision framework that can impact the player’s relationship with certainty and price. *T*rading with an automated system can help to prioritize profit over certainty thereby eliminating the risk of coming in at the top of an upward trend or the bottom of a downward trend, aka, the winner’s curse.

> Prioritising certainty helps bidders avoid negative emotions associated with losing, but also increases the risk of falling victim to the winner’s curse. The winner’s curse is the potential for the winning bid to exceed the value of the item being auctioned (Easley et al. [2010](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR10)).
>
> This leads the bidder with the highest estimation of the item’s true value to win the auction for an exorbitant value (hence the term ‘winner’s *curse*’) (Van Den Bos et al. [2008](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR36)).

Why is this so important? Automated and semi-automated systems can help you navigate and hack the market.

### Hacking The Market

The market is a kind of psychological operation. We talk about sharks and whales as types of traders, but these are also ways to think about the “type” of psychological attack on your emotional state. The goal is to knock you off your game; to make you buy at the top and sell at the bottom.

The best way to fight any PSYOP is to recognize that you’re in one. What role are you playing and what role do you want to play? Are you a dentist or trader? Figure out a way, either through a trading group, mentor, journaling, etc, to get feedback on your trading patterns. According to the paper, obtaining greater awareness about your trading patterns is the only way to identify them and change the behavior:

> Garvin and Kagel ([1994](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR13)) found that bidders adapt their bidding strategies to reduce the winner’s curse. They showed that while inexperienced bidders initially had high rates of the winner’s curse, **these bidders could learn to reduce the effect through feedback**. Furthermore, they found this learning process was aided through the o**bservations of the winner’s curse in other bidders**. This suggests that an individual’s bidding behaviour is a dynamic and malleable process that can be continually adjusted through their bidding experience and through their opponents bidding experience.
>
> However, while this study showed that bidders can adjust their bidding strategy through learning, the effect may not be as influential as first thought. Indeed, Lind and Plott ([1991](https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-020-00259-w#ref-CR24)) found **the winner’s curse was still present in experienced bidders albeit at a reduced magnitude**.

Bottom line—with practice and feedback, the novice can become the pro. Even experienced traders have blind spots, which is where automated trading comes in. Automated trading eliminates the “uncertainty” that causes traders to make poor decisions including:

- the fear of missing out,
- the fear of waiting for a bad trade,
- the fear of wasting time,
- the fear of the negative emotions that come along with a loss or missed trade; and,
- the fear of increased competition.

Each one of these can have an associated ‘cost’ if not managed. To that end, Strategy 76 and 77 are based on an indicator that many experienced traders use, but for whatever reason I didn’t think to use it myself until after reading the paper referenced above. Unfortunately, it isn’t included in the native indicator suite for Ninjatrader. Thankfully, Larry Kann, writer of [Hunt Gather Trade](https://huntgathertrade.substack.com/), was able to create the indicator for us.

These are the performance results for Strategy 76:

![](images/ee6b5adc-b5d7-49f2-a975-9745f3f7195f_3046x598.png)

This is a portfolio of 10 equity future contracts (1 contract per instrument). Six of the instruments are micro contracts and four are mini contracts. In total, the model shows that this strategy makes 172 trades throughout the year, has a percentage of profitable trades of 70% and a net profit of $59K. It is important to note that the percentage of profitable trades is organic, not forced. It is also important to note that this represents **only one side of the trade**. I want to build on this strategy so I think it’s important to start with one side.

The beauty of this strategy is that it can be applied across instruments in a way that is highly customizable yet hard to over-fit. And, Strategy 77 will take Strategy 76 to the next level with the use of a **forecasting model**. I’m getting ahead of myself. First, let’s talk about how to recreate Strategy 76.

### Strategy 76 Description, Command Structure & Download (C#)

<!-- paywall-break: everything below was behind the subscriber paywall -->

Strategy 76 builds on the idea of finding **extreme** signals. An extreme signal is one that is generally driven by extreme buying or selling which is generally created by an institutional player and then exaggerated by retail. Strategy 76 takes advantage of the price action during these events. It is based on **momentum**, not reversion to the mean (I’m sure many of you thought I was going there).

Strategy 76 uses a % of Net Change indicator that was created by Larry Kann, writer of [Hunt Gather Trade](https://huntgathertrade.substack.com/). You can read more about the indicator [here](https://huntgathertrade.substack.com/p/a-couple-of-simple-custom-indicators). It is also embedded in Strategy 76. I encourage you to reach out to Larry for help with any questions. Be sure to mention that you’re coming from ATS.

This is the command structure:

**Enter Long:**

- NetChange is greater than NetChangeMax
- MACD cross above MACD (AVG)

**Enter Long:**

- NetChange is less than NetChangeMin
- MACD cross above MACD (AVG)

**Additional Inputs:**

- NetMaxChange: 1
- NetMinChange: -1
- Stop loss: 1
- Take profit: 3

After working with Ninjatrader’s AI Generate, I’ve started using more “efficient” methods for installing inputs. For instance, instead of ticks, we’re using percent as a unit of measure. I think this is easier for the simulation to handle. Net Change is also based on a percentage. That is, the degree to which the price has changed since open is a percentage calculation and so are the threshold inputs: NetMaxChange and NetMinChange; the former is the upper threshold, while the latter is for the lower threshold. Naturally, the more extreme you get, the fewer trades you get, and the more momentum you have, which tends to bode well for indicators. It might also be good practice to start the strategy one hour later to avoid gap opens.

What’s the logic behind the strategy? It puts us in a space that is rarely achieved without a great deal of prior price movement and indicators love price action. The only assumption we’re making is that the same price action that fueled the initial price action will occur again.

These are the parameters (third column) you’ll want to use to recreate results in the performance review:

![](images/fff474e7-4a26-4858-8577-0c0377b5efcc_3024x591.png)

The first number in the Parameters column is the data series in minutes.

Here’s a gallery of screenshots from the NT8 strategy builder:

![](images/fb58eac3-ad4b-4cda-a93f-fd382343949f_1858x1230.png)

![](images/b4106f5a-3391-444f-b8fc-026cc2c81b64_1847x1237.png)

![](images/af7b0bf3-b575-4df1-90da-bf9b9d7dc9e9_1854x1242.png)

![](images/a52c1f1e-b3a4-4bb5-9688-b3927e4e7ebe_1851x1235.png)

![](images/dffa4237-c08c-4554-bd42-91020e3a4db4_1838x1246.png)

![](images/a529c6d1-b9c2-4a39-8ef4-865489aa5398_1856x1246.png)

*NT8 Strategy Builder Screenshots*

Additional study options may include:

- adding a short leg, but I would suggest testing it on a separate sim account for transparency.
- testing variations around SL and TP.
- reversing the strategy command for trades that occur *between* a certain netchangemin or max rather than outside of. Instead of taking advantage of market behavior at extremes, we can look at a center line. Intuitively, and based on research papers regarding human behavior, it feels like market behavior should be more predictable on the extremes, but there may be some highly predictable areas as well during periods of ‘normal’ activity, especially within certain time periods.
- applying to net change to other strategies. This is how it responds to a simple MACD cross strategy, but what about other *high trade* strategies like Strategy 3?

### Strategy 76 Forward Test

I’ll be forward testing this strategy using a slightly different approach. Instead of one data series, I’ll be using the top three data series for each instrument. For instance, for NQ, I’ll be using 74, 45 and 79 minutes. Each one will trigger at a different time.

![](images/6a64c4e5-92e9-4086-94c7-2f86b1ffc999_2958x537.png)

The other thing I really like about this strategy is that it had no negative data series. I performed an optimization from 30 to 90 minutes and asked to see all results (60 data series from 30 to 90 minutes). Every data series yielded positive results, which speaks to the robustness/strength of this strategy. I look forward to developing it further.

Due to the strength of this strategy, I think it will likely perform well across instruments. If that’s something you want to do, you’ll need to change the embedded data series from NQ to whatever instrument you plan on using. NQ is a good proxy for equities, but you’ll want to use another for energy, ag, forex, rates, crypto, stocks, metals, etc.

The hunt continues…

Strategy 77 builds on 76 with the use of a forecasting model.

If you have any questions about duplicating results, please let me know or comment below.

Contact: AutomatedTradingStrategies@protonmail.com.

---

### Download Strategy 76 for NinjaTrader 8 (C#):

******UPDATE: You need to download the [Net Change Indicator](../../../downloads/gdrive/netchangeindicator-3__16ofASfxTvjkydB0YF6zEuxZs4XoLbimA/NetChangeIndicator%283%29.zip "source: https://drive.google.com/file/d/16ofASfxTvjkydB0YF6zEuxZs4XoLbimA/view?usp=sharing") first for the strategy to work. Click [here](../../../downloads/gdrive/netchangeindicator-3__16ofASfxTvjkydB0YF6zEuxZs4XoLbimA/NetChangeIndicator%283%29.zip "source: https://drive.google.com/file/d/16ofASfxTvjkydB0YF6zEuxZs4XoLbimA/view?usp=sharing") to download the indicator.**

### Click [Here](../../../downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/Strategy%2076.zip "source: https://drive.google.com/file/d/1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/view?usp=sharing") To Download Strategy 76

Download the Strategy to your desktop, keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On

Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
