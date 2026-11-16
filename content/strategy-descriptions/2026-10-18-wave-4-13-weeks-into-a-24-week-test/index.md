---
title: 'Wave 4, 13 Weeks Into a 24-Week Test: Fleet’s Down $75K, W4 Portfolio Down $6K, the Second-Highest Volume Week of the Test Finishes Red & Three Seats Retire'
subtitle: 'Two Red Weeks, One Diagnosis: Repricing Volume. A Stand-Down Manager Beat the Book Through It, and the Three-Rule Fix Starts Monday'
date: '2026-10-18'
updated: '2026-10-18'
url: https://automatedtradingstrategies.substack.com/p/wave-4-13-weeks-into-a-24-week-test
slug: wave-4-13-weeks-into-a-24-week-test
post_id: 220982831
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- Intermittant Portfolio
- Wave 4
- Intermittent Portfolio
- APMs
wordcount: 1035
comments: 0
reactions: 5
description: 'Two Red Weeks, One Diagnosis: Repricing Volume. A Stand-Down Manager Beat the Book Through It, and the Three-Rule Fix Starts Monday'
cover_image: images/73d62892-90fd-46d1-b142-a0f58d08883b_1672x941.png
---

# Wave 4, 13 Weeks Into a 24-Week Test: Fleet’s Down $75K, W4 Portfolio Down $6K, the Second-Highest Volume Week of the Test Finishes Red & Three Seats Retire

*Two Red Weeks, One Diagnosis: Repricing Volume. A Stand-Down Manager Beat the Book Through It, and the Three-Rule Fix Starts Monday*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-4-13-weeks-into-a-24-week-test) · 2026-10-18 · Strategy Descriptions · paid subscribers

![](images/4d9b9bf0-28d1-44f0-892d-51d9d0452b54_1323x561.png)

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

***Housekeeping: The Christmas Package***

*A quick bit of housekeeping today.*

*First, before we dig in, a quick favor: if you like what you read, give it a heart and subscribe. Those hearts show me what you’re most curious about, and that’s how I decide which posts deserve a follow-up.*

*Second, you’ve been asking for the code, so this year I’m wrapping some up for the holidays: On December 25, paid subscribers get the Christmas Package. That includes full source code for a handpicked set of strategies including the entire Navier-Stokes family and the top five strategies on the front page of ATSForwardtest.com at that time (that aren’t already published). If that were today, the list would be: Strategies 159, 170, 158, 134 and 160. The source code for 47A, 102 and 78A are already included with this subscription and*

![](images/d00224a5-9e3d-484b-a687-cdd53503d623_3820x1254.png)

*Front page atsforwardtest.com, sorted b*y* profit factor*

*There’s one condition. **The package goes to paid subscribers on the list as of November 9**. If you’re here today, you’re in. If you join after the 9th, you still get every leased build, the source just won’t be under the tree this year.*

*Okay, let’s get into it!*

---

We’re on the hunt for the holy grail of automated trading strategies and this week the volume came back, 44.6M QQQ shares a session, the second-highest volume week of the test, and the fleet lost $30K anyway.

So why did the second-highest volume week of the test lose money? Most of this week’s crowded hours were one-sided: the CPI hour ran at 2.9 times its normal volume with the move two-thirds one direction, and Friday’s 1:00 hour was 85% one direction on double volume. That’s repricing, not participation.

Thirteen weeks in the data suggests there might be a market this portfolio was built for, and we can tell whether we’re in it with volume gates. There are four volume gates we’ve been testing:

- **Prior-Day Gate**: if yesterday’s QQQ volume ran under 30M shares, take no trades today. Yesterday’s attendance is tomorrow’s forecast.
- **Hour vs Flat Average**: trade only when the last completed hour’s volume beat the average of *all* hours over the past month.
- **Hour vs Its Own Hour**: trade only when the last completed hour beat the average of *that same clock hour* over the past month.
- **The Three Rules:** this is the new Automated Portfolio Manager.

How did these methods do last week compared to the Wave 4 Portfolio?

Now, keep in mind that the full book this week lost $6K over the test period and $2K last week:

![](images/e09a1bec-aa88-4813-9d95-4cd61b3c1c8e_1068x438.png)

Every volume measure performed better (both net income and profit factor) last week as well as over the entire test period. The Three Rules APM performed better over the entire test period with a full test profit factor of 1.42. It’s just one week out of sample, so we’ll see how it does next week.

And what about those single strategies that have been doing well regardless of the market?

The story is Strategy 3, which put up $11,500, the week’s best child by a wide margin and his own best since the July boom, and jumped to third all-time. One new name enters the list: Strategy 130, the scalper, bumps 120a out of the ten. Here’s a look at the top 10 performing strategies across the entire test by net profit, including how they performed last week.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/20c36cbe-4529-42da-b671-96f8cc0b6ad5_1064x887.png)

#### The Trading Derby Update

Ten seats this week, and unlike last week, not all of them bled. Three finished green, and the week belonged to Ricky Riskgate: $10,865, the best seat by a mile, in the heaviest week of the test, which is precisely a risk manager’s job description. He’s third all-time now at $41,721 on a $26K drawdown. Hadiya climbed back above zero for the test, Cary flipped green, and Rita sat out the storms almost perfectly, down $94 on the week.

The other side of the record: Sydney Sessions lost $15,405, the worst seat of the week. Tessa and Tracy took nearly the same 124 trades and split the bill, $9,263 and $9,363.

![](images/73d62892-90fd-46d1-b142-a0f58d08883b_1672x941.png)

#### Three Seats Retire & Three New Managers

Effective Monday, the three worst seats are retired: Charlie Chop at −$64,289, Greta Guardrail at −$54,078, and Sydney Sessions at −$41,366. All three came from the gate family, and together they account for most of the fleet’s deficit.

Last week we debuted a manager with three volume rules and we’ve see that it would have performed better both in *and* out of sample. The three rules avoid the wrong markets by schedule and subtraction. The following three managers, take that one step further. Each one measures a thing the three rules can only infer:

- **The pace manager** keeps a running total of today’s session and checks it every hour against what the total usually is by that hour. The average gates listen to the last hour; pace listens to the whole day so far.
- **The alarm manager** copies the children at all times. If a five-minute window shows volume at three times its normal level, a large price move for that volume, and the move in one direction, he closes every open position and takes no new trades for thirty minutes.
- **The flow manager** classifies each trade as a buy or a sell based on whether it hit the ask or the bid, and copies the children only while buying and selling are roughly balanced. One-sided flow blocks entries.

#### Final Thoughts

Meta and Tesla both report Wednesday after the close. The Fed meets the 27th and 28th the week after, and the next CPI doesn’t print until November 10, after the decision, so the hot September number is the one the Fed decides on.

The forecast for week 14: Monday and Tuesday have nothing scheduled and should bring moderate volume, the kind this book gets paid in. The week’s repricing risk is concentrated in one place: Meta and Tesla report Wednesday after the close, so if repricing comes, it comes Wednesday night, where only the alarm manager is built to act.

Ten full trading weeks plus a stub remain.

If you have any questions, comments or concerns, please contact me here: Celan at AutomatedTradingStrategies@protonmail.com.
