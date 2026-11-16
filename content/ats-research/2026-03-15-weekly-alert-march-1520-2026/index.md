---
title: 'Weekly Alert: March 15–20, 2026'
subtitle: Three data prints, one dot plot, and a Friday you should not trade
date: '2026-03-15'
updated: '2026-03-15'
url: https://automatedtradingstrategies.substack.com/p/weekly-alert-march-1520-2026
slug: weekly-alert-march-1520-2026
post_id: 190954619
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2047
comments: 0
reactions: 6
description: Three data prints, one dot plot, and a Friday you should not trade
cover_image: images/04e07b02-10bf-4aa5-8cd8-c2addf5f905f_720x405.gif
---

# Weekly Alert: March 15–20, 2026

*Three data prints, one dot plot, and a Friday you should not trade*

> [Original post](https://automatedtradingstrategies.substack.com/p/weekly-alert-march-1520-2026) · 2026-03-15 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

> **"Superhuman effort isn't worth a damn unless it achieves results."**
>
> — Ernest Shackleton, *[South](https://archive.org/details/cu31924032382529/page/n3/mode/2up)*, 1919.

![](images/04e07b02-10bf-4aa5-8cd8-c2addf5f905f_720x405.gif)

Well, I’ll just come right out and say it—the forward test had unplanned gaps this week. The exact cause is not confirmed. Any call made for Wednesday daytime is unscoreable because no strategies were active during that session. This will be noted in the scorecard accordingly.

I will work to ensure continuous VPS operation going forward. Where gaps occur they will be documented explicitly so the scorecard reflects only windows where the test was actually running.

All anomaly designations in this alert are derived from triple-lens validation. A designation earns Structural Dead Zone (SDZ) or Structural Edge Window (SEW) status only when the per-trade signal is consistent in direction and magnitude across all three lenses with adequate volume in each. Single-lens or two-lens findings are Watch Items only.

All designations govern strategy entry **enablement** only. Exit logic is handled by each strategy independently.

Equity contract roll week is a work week for ATS, so **no report next week. All tests are disabled this week**, but I’m still providing a scorecard and this week’s calls. Additionally, there are certain strategies that always perform well on Triple Witching and I will tell you what they are as well.

Here’s a one minute overview of top alerts for the week ahead…

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### One-Minute Overview

- Thursday post-FOMC remains the highest-conviction window. Three consecutive weeks of confirmation. FOMC dot plot lands Wednesday at 2pm. By Thursday morning the market has committed to a direction. Enable trend strategies like Strategy 6, 9, 12, 39, 54 and even 106. If we have extreme conditions, 77c may even make an appearance like it did last week. When 77c speaks, I **always** listen. I’ll be adding 20 more strategies to the Incubator for Q2 which starts on March 22. I’ll also be adding 30 APMs now that we have a good framework down.
- Triple Witching—Historically, the strategies that tend to do well during triple witching week are S82, S5, and S6. Consistent losers are: S83c and S3.
- Week-of-month flips from W2 (positive, +$33/trade) to W3 (negative, -$27/trade). Position sizing discipline matters more this week than last.
- Permanent NQ structural dead zones: 8am ET, 9pm ET, 10pm ET.
- Oracle’s earnings beat confirmed the catalyst identification mechanism. The miss came from assuming trend systems could capture gap repricing. They cannot. That distinction is now built into the framework.
- Wednesday is the inflection point. Thursday is when the strategies earn their edge.

For more detail on any of these, keep reading…

#### Scorecard: March 8–13, 2026

You can’t improve without measuring accuracy.

**What the model got right**

- Thursday March 12 delivered. The alert called it the best execution window of the week and it finished at +$33,432 on 416 trades. NQ trend strategies in the 9am through noon window produced +$20,148 on 166 trades. Three consecutive weeks of Thursday confirmation.
- S89 NQ ran all week as called, finishing at +$12,330 on 75 trades at a 57% win rate.
- The Friday TDZ was protective. NQ strategies in the 8am through 10am window on Friday produced -$5,146 on 37 trades. Disabling avoided those losses.

**What the model got partially right**

- 1Enhanced was correctly disabled Wednesday— zero trades fired. Thursday guidance was wrong. The account ran 26 trades Thursday and lost -$6,129. Right on one day, wrong on the other.
- 2Enhanced was called for Tuesday and Friday. Tuesday lost -$1,755 on 30 trades. Friday produced +$7,810 on 6 trades. The Friday side confirmed. The Tuesday side did not.

**What the model got wrong**

- The Oracle overnight TEW was the headline miss. The overnight NQ pool lost -$9,338 on 68 trades. Oracle reported a genuine beat Tuesday after the close, with the stock up 15% Wednesday morning, but trend strategies can’t capture instantaneous gap repricing. The mechanism was wrong, not just the outcome. Perhaps this also explains why Strategy 59 always underperformed.
- S89 HG lost -$5,812 on 19 trades. The 10–11am SEW produced only +$275 on 4 trades. Too small a sample to confirm the designation and the account lost on net.
- The GC suspension call was not followed. The two GC accounts ran and produced +$6,830 combined on 129 trades. The 6pm ET window specifically produced +$11,540 on 3 trades. The suspension recommendation was not enforced and the accounts were profitable. That is a Miss on the call, though the regime rationale for the suspension remains valid.

**What the model could not score**

- Wednesday daytime: the forward test stopped at 5:33am ET and never restarted. The Wednesday TDZ (8:15am through 10:30am ET) and the 11am resolution window have no data. Both are excluded from the denominator. See the data caveat at the top for full context.

#### Change In Model Scoring

With the old scoring system a miss on a strong call is the same as a miss on a soft call. Starting this week each call is assigned a conviction tier at publication time. Tier 1 calls are named in the Top Calls section or carry highest-conviction language. Tier 2 calls are standard strategy guidance. Tier 3 are watch items or conditional calls. A Tier 1 hit earns 3 points, Tier 2 earns 2, Tier 3 earns 1. Partials earn half. Misses earn zero. Accuracy is earned points divided by total possible. Unscoreable calls are excluded from the denominator.

![](images/b317607d-269c-490b-ba94-9877a0d5cbcf_906x925.png)

The Oracle miss and Thursday hit are both Tier 1 and cancel each other out this week. The tier system will show its real value in a week where the top calls diverge from the lower-conviction calls in outcome.

#### The Economic Week Ahead: March 15–20

- **Sunday March 15:** No data. Sunday overnight gap sets the week’s opening tone.
- **Monday March 16:** Retail Sales at 8:30am ET. Empire State Manufacturing at 8:30am ET. Industrial Production at 9:15am ET. With Q4 GDP growth revised to 0.7% annualized, Retail Sales carries elevated importance this week. Temporary Dead Zone for NQ: 8:15am through 10:30am ET.
- **Tuesday March 17:** Housing Starts and Building Permits at 8:30am ET. FOMC Day 1, no announcement. Cleanest trading day of the week. Apply confirmed windows only.
- **Wednesday March 18:** The most structurally complex day of the week. Three distinct phases apply.

  - Phase 1— Morning TDZ: PPI at 8:30am ET. First producer-side inflation read capturing any Iran war energy effects. Disable all NQ strategies from 8:15am through 10:30am ET.
  - Phase 2— Pre-FOMC participation window: 10:30am through 1:45pm ET. This is often the cleanest part of a Fed day. Morning data has been absorbed and the market has not yet entered the policy shock window. Desks reduce risk into the release, which can produce more orderly tape than the open. Enable within this corridor only— W3 10am SDZ means entry from 11am is cleaner than 10:30am.
  - Phase 3— FOMC dead zone: 1:45pm through at least 2:40pm ET. FOMC statement and SEP dot plot at 2pm ET. Powell press conference at 2:30pm ET. This is a hard no-touch zone. The statement and dot plot reprice simultaneously. Powell can extend the move materially through 2:30pm. Do not enable strategies during this phase under any circumstances.
  - Phase 4— Conditional resolution window: 2:40pm through 3:00pm ET only. Once the statement shock and the first part of the press conference have been digested, the market sometimes transitions from headline whip into a more directional move. Enable only if one-sided order flow is already clearly established. If the market is still back-and-filling, stand down entirely. After 3:00pm ET, the W3 structural dead zone takes priority over this window— the SDZ designation was earned independently of the FOMC calendar and overrides the resolution window.
- **Thursday March 19:** Initial Jobless Claims at 8:30am ET. FOMC aftermath plays out overnight and into Thursday morning. Best execution day of the week once direction commits. Do not enable at the 8:30am Claims open. The 8am permanent SDZ applies regardless. Enter after direction confirms.
- **Friday March 20:** March equity-index contracts reach expiration week, and liquidity and roll effects intensify into Friday’s quadruple witching.

#### Regime Classification: Geopolitical Shock (Iran), Active

- No change. The market is pricing elevated geopolitical risk around the Strait of Hormuz, which pushed crude briefly above $100 before retracing toward $93.
- February CPI printed 2.4% YoY headline, with core inflation remaining above the Fed’s 2% target, and predating the Iran war.
- Q4 2025 GDP growth was revised down to 0.7% annualized from the initial 1.4% annualized estimate. Core PCE printed 3.1% annual. Growth is slowing while inflation remains above target. Some analysts are beginning to use a stagflation framing, though the Fed has not formally adopted that language.

#### Top Calls This Week

**Thursday post-FOMC resolution, direction confirmed.** The FOMC dot plot lands Wednesday at 2pm. By Thursday morning the market has committed. This is the highest-conviction execution window of the week. Confirmed W3 windows apply: avoid 8am and 10am SDZs, run in the window between 10:30am and 3pm ET, disable at 3pm W3 SDZ.

**Monday 10:30am post-Retail Sales resolution.** Retail Sales TDZ clears at 10:30am. Enable within the non-SDZ corridor from 10:30am through 2pm ET.

**Tuesday full session within confirmed windows.** No tier-1 data, no FOMC announcement, no earnings catalyst of Oracle magnitude. The cleanest day of the week. Avoid 8am, 9pm, and 10pm permanent SDZs. The W3 10am SDZ also applies.

Every call below is assigned a conviction tier at publication. These tiers are locked and will be used to score the following week’s scorecard.

![](images/3a1e0375-abf1-4147-b6d8-e40061a77468_918x1474.png)

The goal is 90%+ accuracy. We’ve got five levers to pull toward that goal.

- Raise the T1 threshold.
- Make avoidance the primary scoring vehicle.
- Enforce calls operationally.
- Keep the forward test running. (This is harder than it sounds, but I’m getting there.)
- Require mechanism confirmation: a catalyst earns a TEW designation only if the expected move is sustained and directional, not instantaneous and gapped.

Applied retroactively to last week, these five changes move the score from 45.5% to 63.6%; an 18-point gain from process alone.

## Final Thoughts

Equity contract roll week is a work week for ATS, so **no report next week.** Starting March 22, the full revised framework launches: three scoring layers (Hard Rules, Conditional Rules, Observation Only), formal scoring eligibility gates including directional agreement across all three lenses, minimum effect size thresholds, and a separation test. The scorecard splits into Structural Accuracy and Deployment Accuracy. The scored denominator is capped at eight calls per week. Everything else moves to an observation log.

We’ve got a lot going on in Q2. The alert system is tightening up. The Wave 2 APM Experiment starts on March 22 along with an updated Forward Test and Incubator. The Live Test is going strong and I’ll provide an update on that within the week. I’ll also be adding 20 strategies and 30 APMs to the Incubator for Q2. Here’s an overview of how I see these projects evolving together:

![](images/1b4eaff4-21ac-453d-b88b-5001cfb1efaf_1008x824.png)

Fun times ahead! If you have any questions or comments, please reach out. If you’ve reached out and I haven’t responded, please try again. I respond to all email.

**Celan | [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)**
