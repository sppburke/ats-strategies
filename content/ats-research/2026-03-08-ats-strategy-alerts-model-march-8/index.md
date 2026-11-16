---
title: 'ATS Strategy Alerts Model: March 8-13th, 2026'
subtitle: CPI Wednesday. JOLTS Friday. PPI delayed to March 18. Iran. Gold. Crude. The economic and geopolitical calendar this week is the most complex since the model went live.
date: '2026-03-08'
updated: '2026-03-08'
url: https://automatedtradingstrategies.substack.com/p/ats-strategy-alerts-model-march-8
slug: ats-strategy-alerts-model-march-8
post_id: 190200568
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 2830
comments: 0
reactions: 2
description: CPI Wednesday. JOLTS Friday. PPI delayed to March 18. Iran. Gold. Crude. The economic and geopolitical calendar this week is the most complex since the model went live.
cover_image: images/4fb18103-f943-4858-9376-88803715ed20_960x540.gif
---

# ATS Strategy Alerts Model: March 8-13th, 2026

*CPI Wednesday. JOLTS Friday. PPI delayed to March 18. Iran. Gold. Crude. The economic and geopolitical calendar this week is the most complex since the model went live.*

> [Original post](https://automatedtradingstrategies.substack.com/p/ats-strategy-alerts-model-march-8) · 2026-03-08 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

![](images/4fb18103-f943-4858-9376-88803715ed20_960x540.gif)

One of the hardest aspects of automated trading is strategy selection. I am hoping that the automated portfolio managers some of you are helping me to build will greatly assist in this effort and I look forward to sharing the details of the Wave 2 Experiment with you shortly. The experiment was pushed to a start date of March 22, the week after contract roll.

I have also created a weekly anomaly model for strategy alerts. The current model is a work in process, but it’s getting better. It selects strong candidates based on historical performance, current events and anomalies. **These are the alerts for March 8-13, 2026.**

The framework you are reading today looks different from the one I published in January (or even last week), because ten weeks of real forward test data told me where it was wrong. That improvement process never stops.

The original framework had three components: time-of-day anomalies derived from forward test data, week-of-month patterns, and event-day guidance around major economic releases. It was a reasonable first draft. It was also making calls the data did not fully support, applying portfolio-level warnings to instruments that did not need them, and had no language for positive windows at all. It was more avoidance map than strategy alerts. The new framework should also help with accuracy.

The metric I use to measure and improve accuracy is defined as the percentage of published calls that hit or partially hit, weighted and tracked cumulatively. Right now the live score sits at 56.25%, but I’ve made a lot of changes to the model this week. When I retroactively applied today's updated framework to all ten weeks going back to January 4, the score came out at approximately 91%. That number is not a live result. It reflects what the model ***would have called*** if the current rules had been in place from the start.

**What is an anomaly?**

An anomaly, in the way I use it here, is a statistically recurring deviation from what random market behavior would predict. These are not one-off surprises. They are patterns that keep showing up in the forward test data when they theoretically should not if markets were perfectly efficient.

Every anomaly is derived empirically from my own forward test data. They are filtered through strategies I actually run on live data using simulated accounts.

One critical clarification on methodology: **every time-of-day designation in this framework governs strategy enablement for entry, not exit management**. The dead zones and edge windows describe when strategies should be enabled to enter a trade. Once a strategy is in a trade, it runs its own exit logic.

Before getting into the alerts for this week, I owe you a scorecard on how well last week performed.

**Scorecard: March 1-7, 2026**

<!-- paywall-break: everything below was behind the subscriber paywall -->

Last week was a humbling week. My flagship call lost $37,000 and a war I did not have in the model moved crude 7% overnight. Here’s a breakdown:

![](images/68b530f1-e071-48a7-8b65-5c383a40dafe_942x313.png)

**Note: The live tally above reflects only the two weeks scored under the original framework in real time. This week, we’re going to employ a very different model.**

The following statement is not abstract wisdom borrowed from a stoic philosopher. It is hard-won.

> *The most important events are not the ones you prepare for. They are the ones that change what preparation means*

**The model performed on the NQ side. It failed on the Gold side and was completely blind to what happened in crude oil. That blindness is the most important finding of the week and it is shaping how I build the alert going forward.**

**What the model got right**

- S89 NQ delivered: +$20,945 on 142 trades at a 57% win rate. The Q1 event-day edge continued to show up.
- S3 NQ delivered: +$20,985 on 34 trades. Event-day structure held and the alert’s per-trade estimate was confirmed.
- S12 NQ was the standout of the week: +$24,935 on only 16 trades. The alert flagged S12 as a high-magnitude, small-sample play in W1 and it paid off at scale.
- S89 HG held up: +$11,850 on 85 trades at a 66% win rate, quiet and consistent exactly as flagged. The 9am ET and 2am ET avoidance calls confirmed again, with 9am ET losing $6,265 across the portfolio and 2am ET losing $7,080.
- The NQ event-day thesis held broadly with Monday adding $64,526 and Wednesday adding $52,701.

**What the model got partially right**

- S6 NQ fired two trades, both positive at $1,750 and $6,725 for $8,475 total. The event-day edge triggered but the strategy only ran twice. The thesis was correct, the volume was not there to matter at the portfolio level.
- TIhe 1Enhanced and 2Enhanced event-day call split, right for one and wrong for the other. I am treating this as a partial.

**What the model got wrong**

- The Gold 6pm ET flagship call was the most emphatic failure. The 6pm ET entry window finished at -$3,141 on 54 trades. Combined evening session losses for GC and MGC exceeded $37,000. Here is what Gold actually did and why it matters. When the dollar strengthens on a risk-off geopolitical shock, Gold often trades as a dollar instrument rather than a safe haven. The initial Sunday gap higher in Gold was faded through the week as the dollar bid absorbed market fears. Meanwhile CL stayed elevated because its fundamentals were structurally changed. Supply disruption, not sentiment, was the driver.
- The 1pm ET and 4pm ET avoidance calls both appeared to invert, finishing positive on the week. On further analysis, those positive readings reflect exits from morning entries, not entry-time edge at those hours. The framework correctly governs entry enablement only.
- CL: I had no crude oil coverage, no MCL tracking, and no alert language for crude. WTI moved over 7% in a single overnight session. I missed the entire move because crude was not in my data. It is in my data now.

**What the model tends to get right versus wrong**

This is important. What I’ve found is that the calls that do not depend on predicting market direction are more reliable than the calls that do. Structural avoidance calls and week-of-month strategy filters score consistently. Session-specific calls hold in normal macro environments and break in geopolitical regime shifts. NQ event-day calls are reliable when the macro environment is cooperative.

**What’s changing going forward and why**

- **Kill zones replaced by Structural Dead Zones and Temporary Dead Zones.** Structural Dead Zones are permanent avoidance windows confirmed negative across all three datasets regardless of what is on the calendar. Temporary Dead Zones are conditional and only active when a specific tier-1 release is scheduled that week. This stops the model from warning readers away from windows that are only dangerous on event weeks.

- **Positive zone language added.** The original framework was entirely an avoidance map. The new framework adds Structural Edge Windows and Temporary Edge Windows, which are positive designations with the same triple-lens validation requirement. You now have explicit windows to lean into rather than just a list of windows to avoid.

- **All designations are now instrument-specific.** A dead zone for NQ is not automatically a dead zone for HG. **This is something that’s playing out with the APM build out as well.** S89 HG does not inherit NQ event-day sensitivity. Every call now specifies the instrument it applies to.

- **Regime classification added at the top of each alert.** Shipping through the Strait of Hormuz remains severely disrupted. NFP came in at -92,000 against a forecast of +58,000. The labor market is weakening while oil prices are spiking. That combination has a name that starts with stag and rhymes with inflation. Before any specific calls are made, I think we need to start classifying into one of six regimes: Normal Macro, Event-Driven, Event-Dense, Tariff Volatility, Regime Shift, or Geopolitical Shock. The regime classification conditions every downstream call automatically. The US-Israel strike on Iran landed February 28.

- **Temporary Edge Windows now require an identified catalyst.** An earnings report loading the overnight session, a resolution window opening after a major data print, or a clean macro window created by a delayed or absent release. No catalyst means no Temporary Edge Window.

- **EU and UK major releases being added starting next week.** ECB rate decisions and UK CPI enter the tagging queue first. All EU and UK calls will be flagged as watch items until the triple-lens validation earns them a conviction designation.

**Where the model stands and what I am aiming for**

Starting this week the alert organizes every time-of-day call into one of four designations. Two tell you to stay out. Two tell you to lean in. Each designation is instrument-specific and requires triple-lens validation to earn its label. All designations govern when strategies should be enabled to enter trades, not when they should exit. Here’s a breakdown of labels, conditions and actions.

![](images/56f87767-efc4-4414-b1c0-101d69a06ab2_936x293.png)

Where a Temporary Dead Zone and a Structural Edge Window overlap for the same instrument at the same hour, the dead zone takes precedence. Capital protection comes before opportunity capture.

Here’s this week’s complete framework at a glance:

![](images/4e0e52b3-e6e3-47b0-a67d-9290a5e20f02_956x970.png)

**The Economic Week Ahead**

Now, let’s put some context around this framework for next week:

- **Monday March 9:** No major US data. The Iran conflict continues. Crude price behavior early in the week will set the tone for the inflation sequence ahead.
- **Tuesday March 10:** NFIB Small Business Index at 6am ET. Existing Home Sales at 10am ET. NFIB matters because small business sentiment is the canary for tariff pass-through. Earnings: Oracle after the close. This is the most AI-sensitive report of the week. Oracle’s cloud and AI infrastructure guidance will directly load the overnight NQ window Tuesday into Wednesday morning. Do not undersize.
- **Wednesday March 11:** CPI at 8:30am ET. The January CPI print came in at 2.4%. The February read arrives largely before the Iran strike, which landed on the final day of the measurement period. The energy pass-through will be modest at best in this print. The full impact lands in March CPI. If the print is hot, expect the energy pass-through narrative to dominate. In a stagflation environment, a hot CPI can gap NQ down on the initial release, not up. That is the opposite of what trend strategies want at 8:30am ET. Disable all NQ strategies from 8:15am to 10:30am ET. The 11am ET resolution window is the target.
- **Thursday March 12:** Housing Starts and Initial Jobless Claims at 8:30am ET. PPI has been delayed to March 18. Let trend strategies run Thursday morning. The clean Thursday session is the best execution window of the week for NQ trend strategies, sandwiched between Wednesday’s CPI volatility and Friday’s data avalanche.
- **Friday March 13:** GDP (Q4 2025 second estimate) at 8:30am ET. PCE at 8:30am ET. Advance Durable Goods at 8:30am ET. JOLTS at 10am ET. Michigan Sentiment at 10am ET. PCE is the Fed’s preferred inflation gauge. With PPI delayed to March 18, PCE closes the week’s inflation narrative without the producer-side triangulation the market would normally use. A hot PCE has more room to shock because there is no PPI data to contextualize it. Disable all NQ strategies from 8:15am to 10:30am ET.
- **The Tariff Wildcard**

  - Three concurrent tariff events with no fixed timestamps: a potential escalation to 15%, an active legal challenge that could produce an injunction, and a refund process that if accelerated is a direct cash infusion to economy. Any one of these could drop as a headline during any session this week.
  - A 15% tariff announcement is a gap-down event for NQ in whatever session it hits. An injunction blocking the tariffs is a gap-up event.
  - If a tariff headline drops during a Structural or Temporary Dead Zone hour, do not chase the initial move. If it drops during a Temporary Edge Window, let the trend strategies run it. S12, S3, and S89 NQ are directional. They need the move to commit before they earn their edge.

**This Week’s Anomalies**

- March 8-13 is Week 2 of the month. W1 has been the strongest week in Q1 2026. The model does not have a definitive edge call for W2 in Q1 specifically. In Q4 2025, W2 was the dominant week at +$393 per trade. In the 2024 full-year data, W1 led and W2 was moderately positive. The second-half-of-month collapse across W3, W4, and W5 remains the most consistent finding across all periods. We are still in the safe half of the month.
- The overnight NQ entry window is the highest-conviction structural call right now. The strongest entry hours in last week’s portfolio were the 1am ET window at +$37,358 total and the 11am ET window at +$47,598 total, both confirmed by entry-time data. NQ-heavy accounts dominated the top performers. Oracle earnings Tuesday loads the overnight window with the same mechanism that Broadcom provided last week.
- The Gold 6pm ET anomaly is suspended.
- Trump has said strikes on Iran could last weeks. The OPEC+ production increase of 206,000 barrels per day starting in April provides minimal immediate relief since those barrels cannot transit the Strait anyway. CL is structurally bid until de-escalation signals emerge.

**Strategy Guidance**

- S12 NQ — highest priority this week. +$24,935 on 16 trades last week. Enable for the Oracle overnight TEW Tuesday into Wednesday and the clean Thursday morning TEW.
- S3 NQ — consistent across three consecutive weeks. Enable throughout. Disable during the Wednesday and Friday TDZ windows from 8:15am to 10:30am ET.
- S89 NQ — confirmed +$20,945 last week. Maintain exposure. Event-day NQ edge remains intact.
- S89 HG — stays enabled all week. Copper holds its SEW at 10-11am ET and does not inherit NQ event-day dead zones. +$11,850 last week at 66% win rate. Gotta love copper.
- S89 GC — suspended or dramatically reduced until the Gold evening session stabilizes post-Iran.
- 1Enhanced — disabled on the Wednesday CPI event day. Run Thursday.
- 2Enhanced — Tuesday and Friday only at light exposure. The event-day pattern remains unstable.

**Top Calls This Week**

- Overnight NQ, 12am through 3am ET, especially Tuesday night into Wednesday morning following Oracle earnings. This is a TEW loaded with the highest-conviction catalyst of the week. S12, S3, and S89 NQ.
- Wednesday 11am ET post-CPI resolution window. Three consecutive weeks of confirmation at the strongest entry hour in the portfolio. Enable trend strategies the moment the initial CPI move is absorbed and direction becomes clear.
- Thursday morning 9am through noon. No tier-1 data. PPI delayed to March 18. Clean air for NQ trend strategies before the Friday data avalanche. **This is my favorite call of the week. I will be increasing position.**

**Final Thoughts**

This is a lot I know. As we increase accuracy, the amount of documentation I’m providing will be much reduced.

I also want to close with a direct acknowledgment. The US-Israel strike on Iran was not a surprise to geopolitical analysts, but it was a surprise to this model. The lesson is that a strategy portfolio running across five instruments should have at least one instrument that is naturally long crude geopolitical risk. Gold does not reliably provide that exposure. Gold is a dollar and rate instrument first. Crude oil is a physical supply instrument. They diverge exactly when the geopolitical shock is supply-specific, which is what happened here.

Going forward, CL is in the model. The data is being collected. The anomalies will be cross-validated. I will not have a conviction call on MCL for several weeks, but the blind spot is acknowledged and it is closing.

I will also be adding major EU and UK releases starting next week, beginning with ECB rate decisions and UK CPI. Those are the clearest analogues to what I am already tracking on the Fed and US CPI side.

Fun times ahead. If you have any questions or comments, please reach out.

**Celan | [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)**
