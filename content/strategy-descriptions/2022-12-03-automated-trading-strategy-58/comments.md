---
title: 'Comments on: Automated Trading Strategy #58'
post: index.md
post_title: 'Automated Trading Strategy #58'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-58/comments
slug: automated-trading-strategy-58
date: '2022-12-03'
section: Strategy Descriptions
kind: comments
strategies:
- '58'
comment_count: 3
---

# Comments — Automated Trading Strategy #58

**Damian** · 2022-12-04

Yes, please write a tutorial about finding price levels 🙏🤗

---

**Celan Bryant (CB)** *(author)* · 2022-12-05

Will do!

---

**Celan Bryant (CB)** *(author)* · 2022-12-16

RE: support and resistance levels from a question in Substack chat

Q: How much data do you use?

Celan: I start out with 50 days of data on a 60 minute chart and then look for price levels that stand out. These are in the form of commonly used reversal points.

Q: How often do you recalculate them?

Celan: No more than once a day, but it's not unusual for me to use the same price levels for weeks if it warrants. For example, if you used the same price levels above for last week, you would have made ~$1,500 on a profit factor of 3.50 and 12 trades. If you go back to the prior week, we were in a different price range, but you would still come out positive. That's on a 280/200 TP/SL.

Q: Do you use 24hr data or just the day session?

Celan: I use 60 minute data, but the chart I trade on is 1 minute. Use the 60 minute to set your levels, use the 1 minute to trade.

Q: And finally what time (morning before market open, after market close) do you calculate them?

Celan: At the end of the market close.

Comment: I am considering automating the support/resistance levels in strategy 58 so that it would be possible to run a 1 year back test:

Celan: what would be ideal is if we could use optimizations around price levels. You hard code R2 and S2 and optimize R1 and S1. I'll use this to make my final calculations. Also, I've noticed that out of all the pivot/price level indicators discussed in #58, the Fibonacci pivots jive best with my own. Then, there are also days where you want to loosen the reins. I'd say you want to use monthly price levels for big numbers (loosen) and weekly or even daily price levels for low volume days (tighten). It might also be interesting to see if average indicator "levels" could be used across equities.
