---
title: 'Comments on: Automated Trading Strategy #72'
post: index.md
post_title: 'Automated Trading Strategy #72'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-72/comments
slug: automated-trading-strategy-72
date: '2023-09-16'
section: Strategy Descriptions
kind: comments
strategies:
- '72'
comment_count: 4
---

# Comments — Automated Trading Strategy #72

**Kevin Lytle** · 2023-09-17 · ♥ 1

Good evening Celan,

This seems to be an interesting strategy. I am curious how the use of tick bars holds up in forward testing compared to backtesting?  Do they have any of the issues that are inherent in Range or Renko bars?

> **Celan Bryant (CB)** *(author)* · 2023-09-17
>
> Hi Kevin, It's a good question. It's hard to say, but definitely an added risk in terms of testing. Ultimately, it comes down to how the bar is calculated. The main thing to remember is that historical data only has the Open, High, Low, and Close. There is no intra-bar data.  If the strategy calls for anything other than these data points, the script will not use accurate data (price and time) to fill the order. This poses a problem for any strategy that uses Renko and/or calculates on anything other than 'On_bar_Close', which includes 'On_price_change' and 'On_each_tick'. I look forward to seeing how Strategy 72 performs in the forward test.
> Best,
> Celan

---

**Larry Kann** · 2023-09-17

Can't wait to dig into this strategy. But off topic, any good references on permaculture for beginners? I have an odd landscape/area and I don't think I'm using it as efficiently as I could be 😂

> **Celan Bryant (CB)** *(author)* · 2023-09-17
>
> Hi Larry,
> There are many books on the subject. I like classes, but you don't have to take a course. I suggest finding someone to follow on Youtube, Rumble or even Substack. Anyone that's building a homestead is most likely using permaculture principles to do it. Watch a few videos and go with what speaks to you. You can do a lot in odd spaces.
> Hope that helps and good luck with the strategy.
> Best,
> Celan
