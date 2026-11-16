---
title: 'Wave 4, 12 Weeks Into a 24-Week Test: Fleet’s Down $45K, W4 Portfolio Down $4K & The Worst Week Hits on the Lowest Volume'
subtitle: Four of the Five Quietest Sessions of the Test, One Loud Thursday, Five Red Days Out of Five
date: '2026-10-11'
updated: '2026-10-11'
url: https://automatedtradingstrategies.substack.com/p/wave-4-12-weeks-into-a-24-week-test
slug: wave-4-12-weeks-into-a-24-week-test
post_id: 219744095
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- Intermittant Portfolio
- Wave 4
- Intermittent Portfolio
- APMs
wordcount: 902
comments: 0
reactions: 5
description: Four of the Five Quietest Sessions of the Test, One Loud Thursday, Five Red Days Out of Five
cover_image: images/a44d9990-0e1f-40f8-b931-6c1ad8f6aef9_1672x941.png
---

# Wave 4, 12 Weeks Into a 24-Week Test: Fleet’s Down $45K, W4 Portfolio Down $4K & The Worst Week Hits on the Lowest Volume

*Four of the Five Quietest Sessions of the Test, One Loud Thursday, Five Red Days Out of Five*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-4-12-weeks-into-a-24-week-test) · 2026-10-11 · Strategy Descriptions · paid subscribers

![](images/4d9b9bf0-28d1-44f0-892d-51d9d0452b54_1323x561.png)

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

We’re on the hunt for the holy grail of automated trading strategies and this week we hit a milestone, the kind nobody wants to share: the first week of the test where **every session finished red**. Five days, five losses, $241K given back, and the Automated Portfolio Manager’s (APMs) are down $45K; the child strategies they monitor are down $4K.

What went wrong?

From a volume perspective, Week 12 of this test averaged just 29.7M QQQ shares compared to the volume gate’s 34.8M. **Below that line is where this test seems to lose money.** Here’s a chart to show how this has played out over the test last 12 weeks:

![Attendance and the paycheck, twelve weeks](images/585baff5-80be-4cc8-9d54-87d782514424_2179x965.png)

Monday, Tuesday, and Wednesday printed 25.6M, 26.5M, and 25.5M, respectively, **three of the quietest sessions of the entire test.**

Thursday the volume arrived, 49.7M shares, the most since July, and it arrived on bad news: a report put OpenAI’s revenue well under the number the market had been using, and the chip index sank 3.4%. Friday the crowd left again, 21.1M shares, **the quietest session of all twelve weeks**.

Here’s the conundrum: even though the week’s trading volume was well below average (4 out of 5 days), the portfolio lost on the low volume days, but lost hardest on the high volume one.

So **high volume is two different things. Volume without a headline is participation and our strategies like participation**. **Volume with a headline is repricing** which is a high stakes coin toss. The question is: which volume based automated portfolio managers would have worked? What’s the logic for tracking volume?

If we run a quick backtest on trade data:

- the baseline, with no rules, lost $4K.
- Not trading *when the previous day is below the volume gate* made $97K, with a 1.17 profit factor and a much lower drawdown.
- Not trading *if the hourly volume is lower than the average flat average* or *moving average*, did modestly better.

Nothing did as well as three simple volume rules that I’ve built into the next APM. Before I share those rules with you, let’s walk through the APM Portfolio and the Wave 4 Intermittent Portfolio Week 12 performance.

#### Wave 4: Week 12

The APM Portfolio stands at −$44,598; the Wave 4 Portfolio at −$3,950. The following chart shows cumulative totals for each APM and the W4 Portfolio. After this week, five APMs are beating the book, and the book is below zero.

![Eleven seats and the W4 Portfolio, twelve weeks](images/f1a945a7-3ee7-4734-a1b3-52366fa92efd_2180x1380.png)

#### Where Do the Single Strategies Stand?

Of the 37 children strategies, 25 traded. And here’s a look at the top 10 performing strategies across the entire test by net profit, including how they performed last week. Three of the top 10 actually made money:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/b1876a09-c121-4084-8fb8-e99ee9321ae3_1113x772.png)

From a risk perspective, here is the favorite view again, every child and every seat on one chart of net income against max drawdown.

![Return vs risk, twelve weeks](images/65ad0886-9a2a-4963-967c-398d8226deee_1879x1300.png)

#### The Trading Derby Update

Eleven seats, and for the first time in the test, all eleven finished the week red.

![](images/a44d9990-0e1f-40f8-b931-6c1ad8f6aef9_1672x941.png)

The six-figure club lasted one week. Tessa gave back $34,825 and Tracy $35,478, the two biggest seat losses of the week, and they stand at $70,840 and $65,749. Seven of the eleven seats are now below zero for the test, and Sentinel holds the last positive gate seat at $4,298.

Greta’s guardrails paid out a second straight week, saving $6,287 against Charlie.

Leo traded, then didn’t. Poor Leo.

#### Changes Based On The Last 12 Weeks

First, Leo Leader has been removed from the lineup. He needs more time to calibrate. Second, a debut born from the “three volume rule” test above. The new manager tracks children under three volume rules:

- Rule one: he takes a trade only when the last completed hour’s volume beat that clock hour’s own monthly average, any hour of the day or night.
- Rule two: no trades at all the day after a dead session, the prior day must have printed at least 30M QQQ shares.
- Rule three: around every scheduled release, jobs, CPI, PPI, PCE, GDP, both ISMs, the Fed’s statements and minutes, and weekly claims, he closes everything five minutes before and takes nothing new until an hour after.

On the twelve weeks just finished, the three rules together made $77,488 against the book’s −$3,950, with a 1.41 profit factor. Here’s an illustration of the three rules applied across the entire test.

![](images/8ae6ba02-fb4d-4e0f-b07f-18a1242cd2a4_1567x675.png)

I haven’t given this APM a name yet, but it will be added to the Incubator and I look forward to sharing the results with you. We’ll certainly have a chance to see if it works because there’s a lot going on this week.

#### Final Thoughts

The crowd has reasons to come back. CPI prints Wednesday the 14th, the big banks open earnings season the same week, the mainland is back from holiday, and the Fed meets on the 27th and 28th with its minutes already leaning. Attendance decides the paycheck.

![](images/bbe04213-f5d2-43b7-be71-11ac774c88c2_1567x776.png)

So I’m not expecting much from Monday and Tuesday, but Wednesday through Friday could pull us back into the black. The week’s average likely climbs back toward or above the 34.8M gate, and we now know that it matters less whether the week is loud than *which kind* of loud, Wednesday’s volume will be the fire-alarm kind, Friday’s the crowded-room kind.

Half way done, we’ve got eleven full trading weeks plus a stub remaining.

If you have any questions, comments or concerns, please contact me here: Celan at AutomatedTradingStrategies@protonmail.com
