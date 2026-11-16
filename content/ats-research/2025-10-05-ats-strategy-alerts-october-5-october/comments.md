---
title: 'Comments on: ATS Strategy Alerts: October 5 - October 10, 2025'
post: index.md
post_title: 'ATS Strategy Alerts: October 5 - October 10, 2025'
url: https://automatedtradingstrategies.substack.com/p/ats-strategy-alerts-october-5-october/comments
slug: ats-strategy-alerts-october-5-october
date: '2025-10-05'
section: ATS Research
kind: comments
comment_count: 2
---

# Comments — ATS Strategy Alerts: October 5 - October 10, 2025

**Kevin Lytle** · 2025-10-05 · ♥ 1

Hard to say which is happening, pattern break down or anomaly. Could just be an anomaly as we don’t have a government shutdown every week.

I have been doing some research recently on pattern detection and Claude suggested that pattern decay should be monitored and also weighted towards more recent data. Granted this comes from looking for tradable patterns in the actual price/volume data, but might also apply to strategy performance?

> **Celan Bryant (CB)** *(author)* · 2025-10-05 · ♥ 1
>
> Oh I totally agree. Operative phrase "more recent data". I think that's why Markov works so well, and HMM by extension. This is even more evident with automated trading. Using trades rather than price for HMM analysis gives strategy specific changes/observations. Structural states like day of week and time of day can change with institutional flows, which is why I'm hunting for the most persistent hidden states via HMM (eg high edge, neutral, low edge, drawdown). Persistence is key when looking for tradable patterns. I talk about this and introduce a framework I'm building in the next post. Granted, the framework is different from the FIRE approach, which is what I was building up to in the Q4 Forward Test, but I think hunting for hidden, persistent states will produce more consistent results. Hopefully I'll have a chance to build a portfolio that compares both methods in the coming month.
