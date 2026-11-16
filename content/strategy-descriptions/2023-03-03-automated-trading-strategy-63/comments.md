---
title: 'Comments on: Automated Trading Strategy #63'
post: index.md
post_title: 'Automated Trading Strategy #63'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-63/comments
slug: automated-trading-strategy-63
date: '2023-03-03'
section: Strategy Descriptions
kind: comments
strategies:
- '63'
comment_count: 26
---

# Comments — Automated Trading Strategy #63

**Damian** · 2023-03-03 · ♥ 1

I am impressed 😲 I can’t wait to test all the variations by myself. Thank you for the hard work. Have a nice weekend.

> **Celan Bryant (CB)** *(author)* · 2023-03-03
>
> You are welcome. I’m looking forward to adding it to the forward test. Only time will tell…

---

**Damian** · 2023-03-04

Hi,

I am trying to recreate and set strategies. However, the parameters image is hard to read. Especially if there's no line break. The excel file or larger png would be needed. Thanks.

---

**Damian** · 2023-03-04

and... strategy 63g link provides strategy 63h and there's no link for actual strategy 63g.

> **Celan Bryant (CB)** *(author)* · 2023-03-04 · ♥ 1
>
> Updates have been made.
>
> > **Celan Bryant (CB)** *(author)* · 2023-03-04
> >
> > By the way, I think the light bulb finally went off RE using a copy trader on 20 accounts.

---

**Celan Bryant (CB)** *(author)* · 2023-03-04

I’m on it. Thanks for letting me know.

---

**SteveW** · 2023-03-04 · ♥ 1

Likewise I'm really excited about putting this into sim. I usually use the max drawdown to determine whether not I'm over-leveraged. Given all trades are winners, I assume the max DD in backtesting is 0. Given that, is there an opinion on minimal balance required to actually trade this live?

> **Celan Bryant (CB)** *(author)* · 2023-03-06 · ♥ 1
>
> I wouldn’t trade this live until we get a better handle on drawdown, which could be severe at times. This is the reason I want to create a micro based version of 63. I’ll talk more about this in Strategy 64.

> **Celan Bryant (CB)** *(author)* · 2023-03-06 · ♥ 1
>
> There’s a difference between intraday drawdown and end of day drawdown. For the former the drawdown is likely severe, for the latter the drawdown is 0.

---

**Damian** · 2023-03-05 · ♥ 1

I wonder if we can add multi take profit steps for multi contracts and trailing stops in automatic strategies. Did anyone try this?

> **Celan Bryant (CB)** *(author)* · 2023-03-06
>
> I'm sure you can, but not sure how. I'll have to give it some thought.

---

**Willy** · 2023-03-09

What time frame chart is this strategy being run on in the parameters is it based on minute candles, volume or tick? You may consider watching this series of videos in youtube to add some complexity to the algos that are running with regards to dynamic profit targets and SL levels: https://www.youtube.com/watch?v=UKiMcRcGZlI&ab_channel=j2AlgoTrader

> **Celan Bryant (CB)** *(author)* · 2023-03-09
>
> All strategies are minute based. The period in the parameters column is the data series for a minute chart. If period is 5, then you’ll want to use a 5 minute chart. Thanks for the video recommendation. Will review.
>
> > **Willy** · 2023-03-09
> >
> > Gotcha. What I can't figure out is why when I use market replay to test this on a 5 minute chart it loses a ton of money if it's profitable live? What do you set slippage to / do you close positions EOD on backtests? Ive found backtests to be wildly different than actual performance if it is on strategy analyzer as opposed to market replay
> >
> > > **Celan Bryant (CB)** *(author)* · 2023-03-09
> > >
> > > 1) Why are you testing this on a 5 minute chart? 2) Market replay is better than the Strategy Analyzer. Forward testing on live data is better than Market replay.  3) We've spent a lot of time talking about backtest accuracy. I suggest you read the January update for an overview.
> > >
> > > > **Willy** · 2023-03-09
> > > >
> > > > I was trying to replicate the results of the test with the time frames and couldn’t figure out why it was different results. Will review, thanks
> > > >
> > > > > **Celan Bryant (CB)** *(author)* · 2023-03-09
> > > > >
> > > > > I understand. I don't see a 5 minute time frame for any of the 63 variations so didn't know which one you were trying to replicate. This is one of the more complex strategies we have in terms of implementation. Let me know if you need additional help.
> > > >
> > > > > **Celan Bryant (CB)** *(author)* · 2023-05-23
> > > > >
> > > > > Did you figure it out?

> **Celan Bryant (CB)** *(author)* · 2023-05-23
>
> Hi William, I have some extra time on my hands so I've been reviewing these videos. They are great. Thanks for sharing. I highly recommend to anyone else looking for novel ways to use the Strategy Builder. I like to avoid complexity as much as possible as I think it adds to the likelihood that backtest results will be inaccurate, but complexity is in the eye of the beholder, which in this case is a simulation. In other words, I think these videos exposed some blind spots on my end. I look forward to testing some of these structures out. I've comped your subscription with 30 days. Thanks again, and please let me know if you have any other recommendations.
> Celan
>
> > **Willy** · 2023-05-27
> >
> > Thanks CB. I am glad you found them as helpful as I have. The dynamic stops can be a game-changer. I have found that it’s hard to run all these time-based strategies constantly because the ninjatrader software goes offline when the computer sleeps or updates. How do you work around that?
> >
> > > **Celan Bryant (CB)** *(author)* · 2023-05-27
> > >
> > > Try a VPS provider. I talk about this in the FAQs.

---

**Celan Bryant (CB)** *(author)* · 2023-04-18

As a quick note, if you're having difficulty duplicating results, you might try changing from EST to CST. If you're running a VPS, you might try toggling back and fourth between Chicago and NY.

---

**Lisa Sheehan** · 2023-05-22

I am unable to download 63a, b, c, d & e.  Please advise. Thanks, Lisa

> **Celan Bryant (CB)** *(author)* · 2023-05-22
>
> Hi Lisa, Thanks for letting me know. I've updated these links personally. I can't even begin to speculate on how it happened in the first place. You should be able to download now. You can test by duplicating results from the Strategy Description. Also, be sure to update contracts to the most recent front month.  Please let me know if you need any help with implementation. This is a difficult one. -Celan
>
> > **Lisa Sheehan** · 2023-05-22 · ♥ 1
> >
> > Thank you.
