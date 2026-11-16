---
title: 'Comments on: Automated Trading Strategy #85: A Spread Strategy Created With The Help of LLMs'
post: index.md
post_title: 'Automated Trading Strategy #85: A Spread Strategy Created With The Help of LLMs'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-85-a-spread/comments
slug: automated-trading-strategy-85-a-spread
date: '2024-08-22'
section: Newsletter
kind: comments
strategies:
- '85'
comment_count: 9
---

# Comments — Automated Trading Strategy #85: A Spread Strategy Created With The Help of LLMs

**Ashley hedges** · 2024-10-25 · ♥ 1

how do you enter a position with this strategy, are you legging in mnq against nq, i.e. when you see the spread at an entry level, you would go long nq against going sht mnq, with separate orders? what about slippage? re parameters what does period determine in the strategy?

> **Celan Bryant (CB)** *(author)* · 2024-10-28
>
> Spread = (NQ price * 20) - (MNQ price * 2 * 10)
>
> If the spread is greater than EntrySpreadThreshold, it goes short NQ and long MNQ. If the spread is less than -EntrySpreadThreshold, it goes long NQ and short MNQ.
>
> It exits the position when:
>
>     For short positions: the spread falls below ExitSpreadThreshold
>
>     For long positions: the spread rises above -ExitSpreadThreshold
>
> Note, the strategy only enters a position when the market is flat and uses a 1:10 ratio between NQ and MNQ contracts.

> **Celan Bryant (CB)** *(author)* · 2024-10-28
>
> I've just sent out a general inquiry to the group to see if anyone else is forward testing this strategy. It's a funky strategy with some wild results. *Fingerscrossed*

---

**Ashley hedges** · 2024-10-25 · ♥ 1

what does period determine as a parameter in the strategy?

> **Celan Bryant (CB)** *(author)* · 2024-10-28
>
> Hi Ashley, period is the time series which is in minutes.
>
> > **Ashley hedges** · 2024-10-29 · ♥ 1
> >
> > very interesting, the code is referencing the prior bars close for mnq in calculating the spread between nq and mnq, and your input value for period, which is the number of minutes for the mnq bar ranges from 20 to 100 (minutes). None of the results on the performance table represent a 1 minute bar for mnq? How come the spread is not calculated as the difference between the current tick for nq minus mnq?
> >
> > > **Celan Bryant (CB)** *(author)* · 2024-10-29
> > >
> > > Hi Ashley, That's an interesting observation. Have you tried changing it and running both forward tests concurrently? Since this calculates on each tick instead of on each bar, I'm not sure if it would make a difference. It also presents some very unique challenges in terms of trying to duplicate results in a live test. I do remember conducting 1 week of forward tests on this. It performed so well ($40 to 80K per day) that I tried running it live and got completely different results. That's the first time that's happened between a forward test and a live test. Perhaps your change will help to align? I also noticed a real time tick filter feature on NT8 that Im pretty sure is new, but will likely help with strategy like this. I hope that helps.  https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?options_marketdata.htm
> > >
> > > If you don't mind, can we follow this up in chat. We can share files/images:  https://substack.com/chat/259909/post/a708a408-4486-433f-b807-0942f5b3c201
> > >
> > > > **Ashley hedges** · 2024-10-30
> > > >
> > > > can I ask what the difference is between a forward test and a live test..e.g. a forward test would wait a period of time in this case maybe 2 weeks of data to be accumulated then apply the strategy to the now new data for the system, right? in contrast, live test would be running the strategy in real time day  to day with incoming live data, right?  You said, "you were not sure  calculating on each tick would make a difference"... but I beg the question, comparing the current tick to prior bars close makes a big difference in spread values.  And if you got 40 to 80 k per day, that's an enormous difference with relation to the performance in the strategy description...   Only difference between live and the 40k per day results must be due to the fact of  latency in live data, vs historical tick data after session is over... am I correct?  The spread values on a tick basis are very consistent within range bound values, only problem would be execution, and the fact that if you are selling nq and buy mnq at a spread of +1( 1 handle spread of nq  over mnq), the spread would change quickly and slippage would garner a poor execution... does this sound about right?
> > > >
> > > > > **Celan Bryant (CB)** *(author)* · 2024-10-31
> > > > >
> > > > > it does.
