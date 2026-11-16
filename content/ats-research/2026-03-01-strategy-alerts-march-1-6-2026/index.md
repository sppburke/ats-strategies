---
title: 'Strategy Alerts: March 1-6, 2026'
subtitle: BIG WEEK ahead. NFP Friday. Broadcom Wednesday. ISM Manufacturing Monday. Get your screens ready.
date: '2026-03-01'
updated: '2026-03-01'
url: https://automatedtradingstrategies.substack.com/p/strategy-alerts-march-1-6-2026
slug: strategy-alerts-march-1-6-2026
post_id: 189473010
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2770
comments: 0
reactions: 3
description: BIG WEEK ahead. NFP Friday. Broadcom Wednesday. ISM Manufacturing Monday. Get your screens ready.
cover_image: images/00c29157-05da-479e-8852-0fd89082650e_2816x1536.png
---

# Strategy Alerts: March 1-6, 2026

*BIG WEEK ahead. NFP Friday. Broadcom Wednesday. ISM Manufacturing Monday. Get your screens ready.*

> [Original post](https://automatedtradingstrategies.substack.com/p/strategy-alerts-march-1-6-2026) · 2026-03-01 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

> "What we observe is not nature itself, but nature exposed to our method of questioning."
>
> -- Werner Heisenberg

![](images/00c29157-05da-479e-8852-0fd89082650e_2816x1536.png)

This is another big week. Get your screens ready!

One of the hardest aspects of automated trading is strategy selection. I am hoping that the automated portfolio managers (APMs) some of you are helping me to build will greatly assist in this effort. I have also created a weekly anomaly model for strategy alerts. The current model is a work in process. It selects strong candidates/alerts based on historical performance and current events/anomalies. These are the alerts for March 1-6, 2026.

An anomaly, in the way I use it here, is a statistically recurring deviation from what random market behavior would predict. These are not one-off surprises; they are patterns that keep showing up in the forward test data when they theoretically should not be if markets were perfectly efficient.

I track several categories:

- Time-of-day anomalies are intraday patterns baked into market microstructure.
- Week-of-month anomalies are patterns tied to specific weeks of the calendar month.
- Event-driven anomalies are behavioral signatures the market leaves around scheduled economic releases: NFP, ISM, ADP.

Every anomaly is derived empirically from my own Incubator and Forward Test data. They are filtered through strategies I actually run on live data using simulated accounts.

This week I am introducing a triple-lens validation. I am cross-referencing every anomaly against three independent datasets: the Q1 2026 Forward Test, the Historical Forward Test going back to January 2024, and the Incubator. An anomaly that shows up in only one dataset gets flagged. An anomaly that shows up in all three earns the highest conviction.

Before getting into this week, however, I owe you a scorecard on how well last week performed.

> "The first principle is that you must not fool yourself, and you are the easiest person to fool."
>
> -- Richard Feynman

#### How Did Last Week’s Forecasts Perform?

The alert model is only useful if I track what it gets right, what it gets wrong, and why. Here is the accounting for last week, February 22-28.

<!-- paywall-break: everything below was behind the subscriber paywall -->

**Score: 6 hits, 1 partial, 5 misses. Accuracy: 54.2%.**

The score to beat is 61.8%. We are below the line. Here is the breakdown.

**What the model got right:**

- S6 sit-out (W4 weakness) was the most emphatic validation of the week. S6 ran 12 trades anyway and lost $27,335 at an 8% win rate. If you followed the alert and disabled S6, you kept $27K in your account. IMO that single call justified the entire alert.
- Sit out NQ Friday before 11 AM EST (PCE). NQ lost $11,591 before 11 AM EST on Friday. The structural weakness and the event risk were pointing the same direction, and they delivered.
- Friday worst window. Friday was the worst day of the week at minus $25,342. The PCE collision call was dead accurate.
- Wednesday after 11:30 AM EST is weak. Wednesday from late morning onward: minus $2,311. The afternoon structural fade held.
- S3 NQ positive in W3/W4. S3 made $5,735 on 31 trades. Confirmed as a multi-week performer.
- S89 HG add. Plus $1,538 on 44 trades at 59% win rate. Quiet but positive.

**What the model got partially right:**

- Gold evening window. The evening window overall was positive at plus $6,810, but the 7 PM EST hour was negative. The 6 PM EST hour at plus $8,640 for GC was the actual star. The direction was right; the secondary hours were wrong.

**What the model got wrong:**

- Sit out NQ Tuesday 8 AM-10 PM EST. NQ made $4,635 in that window. Tuesday was the second-best day of the week at plus $24,367. The market had already priced the Section 122 response over the weekend.
- Best window: Tuesday 10 PM EST through Wednesday 10 AM EST. Zero trades fired in the overnight window. The structural tailwind did not materialize.
- 3 AM EST cluster. This was the worst miss. The 3 AM EST hour was the worst hour of the week: minus $21,254 across 137 trades at minus $155 per trade. Complete inversion. Two out of three datasets say this edge does not exist. It has been on a three-week decline. I am demoting it.
- S89 NQ pre-announcement window. Minus $165 on 5 trades. The full dataset tells the story: S89 NQ is actually worse on event days (minus $321 per trade) than non-event days (minus $68 per trade) in the 7-9 AM EST window. This call was backwards. I am dropping it.
- Post-announcement 10 AM EST resolution window. The 11 AM EST hour overall lost $4,253. The full dataset shows no meaningful post-announcement edge. Event days average minus $37 per trade; non-event days average minus $40 per trade in that window. Dropped.

**What this means:** The protective calls (sit out S6, sit out NQ Friday, avoid afternoon weakness) were the strongest performers. The directional calls (best window, 3 AM cluster, pre-announcement, post-announcement) underperformed. The model is better at telling you when NOT to trade than when TO trade. That insight not only changes the anomalies I’ll track going forward, but how I weight this week’s alerts.

Now let’s get into the week ahead…

#### Section 122 Week Two

The Section 122 baseline tariff is now one week old. The initial market reaction was more benign than expected. Meanwhile, the $160 to $175 billion refund question remains with the Court of International Trade. That uncertainty continues to support Gold structurally.

#### The Trading Environment: data-heavy, earnings-heavy week

The economic calendar is loaded and the earnings calendar brings big moving names.

- Monday, March 2: ISM Manufacturing at 10 AM EST. Previous: 52.6, Forecast: 53.0.
- Tuesday, March 3: No major economic data. Earnings: CrowdStrike (after close), Best Buy, Ross Stores, AutoZone.
- Wednesday, March 4: ADP Employment at 8:15 AM EST. ISM Services at 10 AM EST. Fed Beige Book. Earnings: Broadcom (after close)
- Thursday, March 5: Jobless Claims at 8:30 AM EST. Unit Labor Costs and Productivity at 8:30 AM EST. Earnings: Costco, Kroger, Ciena.
- Friday, March 6: Nonfarm Payrolls at 8:30 AM EST. Unemployment Rate. Average Hourly Earnings. Previous NFP: 130K. Forecast: 79K. This is the big one. The January print already showed federal payrolls declining by 34K.

**Earnings to Watch:** Broadcom on Wednesday is the most NQ-sensitive report of the week. After NVIDIA’s report moved markets last week, Broadcom’s AI infrastructure guidance will either stabilize tech sentiment or amplify the selloff. CrowdStrike on Tuesday and Costco on Thursday round out the week. I missed NVIDIA last week and I am not making that mistake again. These earnings will directly impact NQ and ES overnight and intraday volatility.

Now let’s get to what this means for your strategy portfolio.

#### This Week’s Anomalies

**March 1-6 is Week 1 of the month.** In Q1 of 2026, the first half of the month is where the edge lives. W1 is the only positive week at plus $17 per trade across 5,834 trades. In 2024 full-year data, W1 led at plus $116 per trade across 6,033 trades. However, in Q4 2025, W2 was the dominant week at plus $393 per trade while W1 was the worst at minus $286.

The pattern alternates, not as much as day of week, but more than I originally thought. What does not alternate is the second-half collapse: W3 is negative in five of six measured periods, W4 in four of six, and W5 in five of six. The first two weeks of the month outperform the last three, and right now in the Q1 2026 forward test, W1 is the stronger of the two.

> "The impediment to action advances action. What stands in the way becomes the way."
>
> -- Marcus Aurelius

**Structural Kill Zones (cross-validated across all three datasets)**

These hours are negative in the Q1 Forward Test, the Historical Forward Test, and the Incubator. Three out of three datasets agree. These are the most reliable findings in the entire model.

- 1 AM EST: averages minus $47, minus $291, and minus $41 per trade across the three datasets respectively. This is the deepest consistent kill zone. No strategies should be entering at 1 AM EST.
- 8 AM EST: averages minus $57, minus $36, and minus $90 per trade. This is the pre-market trap. The hour before the cash open consistently destroys value. This is not event-specific; it is structural.
- 12 PM EST: averages minus $36, minus $15, and minus $8 per trade. The lunch hour fade. Mild, but persistent.
- 3 PM and 4 PM EST: both negative across all three datasets. The afternoon session after 2 PM EST is a consistent grind lower in strategy performance.

**Gold 6 PM EST is the flagship anomaly.**

This is the highest-conviction call in the entire alert model. Cross-validated across all three datasets:

- Q1 2026 Forward Test: GC/MGC at 6 PM EST averages plus $216 per trade on 117 trades. S89 GC specifically averages plus $394 per trade on 46 trades.
- Historical Forward Test: GC/MGC at 6 PM EST averages plus $384 per trade on 14 trades.
- Incubator: GC/MGC at 6 PM EST averages plus $488 per trade on 57 trades.

That is 188 Gold trades across three independent datasets spanning 2024 through 2026, all positive, averaging plus $280 per trade combined. The 7 PM and 8 PM EST hours are negative or mixed. 6 PM EST is the window.

With the tariff refund uncertainty creating bond market jitters and Section 122 keeping inflation risk elevated, **Gold has a macro tailwind stacked on top of the structural session edge.**

**5 AM EST is a quiet structural edge.** Positive across all three datasets: plus $17, plus $100, and plus $9 per trade respectively. Small, but consistent. This is the European open overlap window.

#### Event-heavy weeks favor specific strategies, not the portfolio

This is a new finding and one of the most actionable in this week’s alert. When I looked at blended portfolio performance on event days versus non-event days, the signal was blurred. When I broke it down by individual strategy, the picture sharpened *dramatically*.

**S6 is not the same strategy on event days as it is on non-event days**. The market is not the same market when NFP is on the calendar. The river changes, and S6 changes with it.

> “No man ever steps in the same river twice, for it is not the same river and he is not the same man.”
>
> -- Heraclitus

S6 has a plus $3,001 per trade event-day edge. On event days in Q1 2026, S6 averages plus $2,144 per trade. On non-event days, it averages minus $858. That is not a marginal improvement. It is a complete inversion. S6 goes from its worst self to its best self when events are on the calendar. The Historical Forward Test confirms the pattern: comparable longer-timeframe NQ strategies like S6 NQ (plus $1,144 edge) and S9 NQ (plus $2,200 edge) show the same behavior.

With ISM Monday, ADP Wednesday, ISM Services Wednesday, and NFP Friday, this week puts four major events in front of S6 during its best calendar week. W1 plus event density is S6’s ideal environment.

S3 NQ has a plus $470 per trade event-day edge. Event-day average: plus $566. Baseline: plus $96. Across 44 event-day trades. The Historical Forward Test shows the Strategy 3 family with a plus $610 per trade edge on events.

Strategy 12 NQ has a plus $1,658 per trade event-day edge. Event-day average: plus $1,463 on 19 trades. Small sample, but large magnitude. Worth watching closely this week.

Key takeaway: this is not a week to reduce NQ exposure across the board. It is a week to concentrate NQ exposure in the strategies that thrive on events (S6, S3, trend, momentum based strategies) and reduce or disable the ones that get hurt. The event-day edge is strategy-specific, not portfolio-wide.

**NFP Friday at 8:30 AM EST.** The forecast at 79K versus 130K previous represents a significant expected slowdown. If the number comes in soft with federal layoffs accelerating, NQ could gap or spike. The 8 AM EST hour is a cross-validated kill zone (negative in all three datasets), and the 9 AM EST hour runs minus $36 per trade in Q1 2026. The structural and event risk are pointing the same direction. Sit out until the data clears, then let S6 and S3 (or other trend/momentum based strategies) run the resolution.

**Wednesday is triple-loaded.** ADP at 8:15 AM EST, ISM Services at 10 AM EST, and Broadcom after the close. Three potential volatility injections in one session. The 8 AM EST kill zone applies to the pre-ADP window. The 12 PM EST kill zone applies to the post-ISM window. After the morning data clears, the afternoon resolution is where trend strategies earn their edge. Do not blanket-disable NQ on Wednesday. Disable it during the kill zone hours, then let the event-day strategies work.

#### Strategy Guidance

- S6 NQ: Back in play and elevated.
- S89 GC: The strongest strategy in the full Q1 dataset at plus $41 per trade on 1,226 trades.
- S89 HG: Plus $29 per trade on 545 trades in Q1.
- S89 NQ: Plus $40 per trade on 862 trades in Q1.
- S3 NQ: The highest average per trade in the full Q1 dataset at plus $233 per trade on 216 trades.
- S12 NQ: Plus $1,081 per trade in W1 on 21 trades.
- 1Enhanced and 2Enhanced: Both have negative event-day edges (minus $225 and minus $212 per trade respectively). Consider disabling them on Wednesday and Friday, or at minimum reducing exposure during the data-release hours. Let them run on Tuesday and Thursday when the calendar is clean.
- Sit out all NQ strategies Wednesday 8 AM-11:30 AM EST. ADP at 8:15, ISM Services at 10.
- Sit out all NQ strategies Friday before 11 AM EST. NFP at 8:30 AM EST. This call was validated last week and the logic is identical.

#### Confluence Windows

- **Best window of the week: Gold 6 PM EST every day.** Cross-validated across three datasets and 188 trades spanning two years.
- **Monday/Tuesday pre-market (5-7 AM EST).** The 5 AM EST hour is positive across all three datasets.
- **S6 and S3 on event days, post-data.** This is the new finding. These strategies thrive on the directional moves that follow major economic releases.
- **S6 overnight window in W1.** S6’s biggest W1 trades historically fire in the 3 AM and 6-8 AM EST windows.

#### Final Words

The model is earning its keep on protective calls but not on directional calls. That asymmetry is informative: in a regime-shift environment, knowing when NOT to trade is more valuable than knowing when to trade.

This week’s alert is built differently. Every anomaly has been cross-referenced against three independent datasets. The findings that survive all three lenses are the ones I have the highest conviction in: Gold 6 PM EST, first-half-of-month strength, and the structural kill zones at 1 AM, 8 AM, and 12 PM EST.

The event-day strategy analysis is new, and I think it changes how we approach weeks like this one.

This anomaly model is a work in progress. I track what the data tells me, update confidence when the data shifts, and avoid falling in love with patterns that stop working. If you have any questions feel free to reach out directly:

Celan, AutomatedTradingStrategies@protonmail.com
