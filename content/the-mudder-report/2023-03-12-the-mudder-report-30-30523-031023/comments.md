---
title: 'Comments on: The Mudder Report 3.0: 3/05/23 - 03/10/23 (Week 10)'
post: index.md
post_title: 'The Mudder Report 3.0: 3/05/23 - 03/10/23 (Week 10)'
url: https://automatedtradingstrategies.substack.com/p/the-mudder-report-30-30523-031023/comments
slug: the-mudder-report-30-30523-031023
date: '2023-03-12'
section: The Mudder Report
kind: comments
comment_count: 2
---

# Comments — The Mudder Report 3.0: 3/05/23 - 03/10/23 (Week 10)

**Rogue** · 2023-03-23 · ♥ 1

I believe many quants are challenged by the question as to the conditions that warrant discretionary trading over systematic. I don't know the answer but it does raise important questions.

The bank run that started around March 8 saw a massive squeeze in US Treasuries with US 2 years rallying over 100bps in 3 days. You cannot project when these events happen but you can react and I believe there is scope in your current framework to calibrate things further so you don't completely give back returns or at least survive. So a few thoughts below:

1. How correlated are the strategies relative to one another and during periods of peak volatility what do the drawdown profiles look-like when you backtest. Ideally you don't want to see multiple strategies with the same drawdown profile overlayed on top of one another. Correlation between US Equities and US Treasury futures completely flipped on the bank run, hence why many got their faces ripped off.
2. If positions are a function of realised volatility and you have one-off or irregular events, should perhaps look to incorporate forward-looking measures such as option IV to reduce risk either by dialing down position sizing and/or number of trades.
3. A reason why you could choose to potentially intervene and shut off a system temporarily would be an argument on general market liquidity and ability to execute in a fast moving market where bid/offer spreads widen. This is important because if liquidity dries up for a particular asset, it should probably be removed from the strategy. E.g. TUs (US 2s) saw top of book fall from 1800 contracts either side to around 50. So measuring market liquidity in some of these big juggernaut asset classes like ES, TU etc I think are also vital to the survival of a strategy through these type of vol shocks

> **Celan Bryant (CB)** *(author)* · 2023-04-18
>
> Hi Rob, Apologies for the delay. Thanks for the comment.
>
> It might seem like a hard question "Discretionary vs Systematic", but it's not. You've already outlined the situations to be mindful of. The issue is that both risk and opportunity thrive in the same highly volatile waters so the rat brain convinces you to take on more risk. In the end, the higher the risk, the more you need to be in discretionary mode.
>
> 1) We haven't done any correlation studies on these strategies, but it's a good question. How would you recommend setting this up? Which metric are we testing for correlation and over what time period?
>
> 2) Yes, I highly recommend sizing up/down based on the trade environment and the size of your account. These strategies are not meant to be static. I know we would all like to find a strategy that works through every event, but indicators tend to diverge in irregular markets so this approach only works if you have a way to define those irregular markets (as you've tried to do above). Until then, I think semi-automation is key, especially during economic events that may cause a high degree of volatility.
>
> 3) Liquidity is rarely an issue, but you're right, it's important to have some way to account for it without cutting off your trade opportunities. Strategy 65 is the first strategy we have that uses volume to calculate indicator values. So far the strategy is performing very well.
>
> Celan
