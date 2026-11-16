---
title: 'Wave 3 Takes The Seat: Twelve Strategies, Five APMs, Three Philosophies of Edge'
subtitle: 'Every strategy is a brilliant idea right up until the market changes the question. '
date: '2026-05-16'
updated: '2026-05-23'
url: https://automatedtradingstrategies.substack.com/p/wave-3-takes-the-seat-twelve-strategies
slug: wave-3-takes-the-seat-twelve-strategies
post_id: 197903908
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- APM
strategies:
- '115'
wordcount: 1469
comments: 0
reactions: 5
description: Every strategy is a brilliant idea right up until the market changes the question.
cover_image: images/24f31362-3f4b-4966-9247-6d6365da183b_1024x559.png
downloads:
- file: downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.pdf
  source: https://drive.google.com/file/d/1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/view?usp=sharing
---

# Wave 3 Takes The Seat: Twelve Strategies, Five APMs, Three Philosophies of Edge

*Every strategy is a brilliant idea right up until the market changes the question.*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-3-takes-the-seat-twelve-strategies) · 2026-05-16 · ATS Research · paid subscribers

***Disclaimer**: This is strictly for learning purposes. This newsletter documents my personal journey building automated futures trading strategies. Nothing here is financial advice. Trading futures is extremely risky. I trade sim accounts for testing and real accounts at my own risk. Past performance does not guarantee future results. If you trade based on anything I write here, that is entirely your decision and your risk. Be prepared to lose your entire account. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

![](images/24f31362-3f4b-4966-9247-6d6365da183b_1024x559.png)

Every strategy you have ever run has the exact same structural flaw: **it does not know when to sit out.** What if the fix is an independent layer sitting above the strategy, deciding which trades are worth taking?

That is an **APM (Automated Portfolio Manager)**. It is the seat an institution fills with a desk, a quant team, and a risk department. It is the exact mechanism I have been obsessed with for years, but unable to build until now.

**The Wave 3 Guide hands you five of them at once**. Running on simulated, real-time data streams using a shared signal stream. We kick off a three-week sprint this **Sunday evening, May 17**. Treat it as an experiment to dissect or a masterclass to learn from; the setup is identical either way. The Wave 3 Guide below is a 10-page blueprint explaining the entire framework, complete with the direct download links to the APMs. If you haven’t done so already, please email me for a universal license that can be used across all APMs and strategies.

#### What is An APM

If you are new here, an APM sits on top of a portfolio of automated strategies, dynamically filtering which trades to execute and which to let pass based on its own internal logic. I don’t have a legacy institutional infrastructure. I have a tight development circle, a strategy incubator, an AI coding partner that did a massive amount of the heavy lifting on the build, and a portfolio layer that now runs that entire institutional framework on a single laptop.

Let me be precise about the architecture: **AI helped me build these, but there is no AI** ***inside*** **them.** No opaque model is making the call at runtime. While a “model in the loop” is the ultimate destination for strategy selection (read: weekly alert models selects best child strategies to run for the week), currently model decisions are driven by Hidden Markov Model (HMM) states, z-scores, and operational circuit breakers. I’ll be publishing an update to the Weekly Strategy Selection model tomorrow, but you can view the latest post [here](../2026-05-10-top-10-automated-trading-strategies-983/index.md). Wave 3 is the live-sim arena that tells me which APMs earn that feed. The APM is the retail seat. It is our leverage.

#### The Numbers Behind the Cohort

The numbers are exactly why this is worth your Saturday evening. The child strategies are not random picks; they are the absolute best performers from the F2026 forward test, systematically assigned to the specific instruments and intervals where they earned their stripes.

Year-to-date, the performance of these strategies speaks for itself:

- **Strategy A:** +$131K
- **Strategy B:** +$98K
- **Strategy C:** +$62K
- **Strategy D:** +$60K

Those four alone clear **$350K on the year**. I tell you exactly what the are in the Wave 3 Guide. Furthermore, Strategy 115 (affectionately known as *fundedtraderlive* or *FT*) has never been published until this guide. A few of you have spotted this strategy consistently climbing the Weekly Strategy Alerts leaderboard and asked for it—well, today you get the strategy itself. All of them go into Wave 3.

For every child strategy, you get the exact instrument to run it on and the specific data series to run it against. This isn’t an early look at an orange juice report; it is the exact, named data series for each forward-tested strategy. Those of you that have been at this for a while know the value of what I’m saying here.

Now for the part I find genuinely beautiful.

A traditional strategy backtest overfits because it is fitting rules to historical price, and price history is mostly noise. Optimize it hard enough and you’ve memorized the noise. It tests like a dream and dies its first live week. Every single one of you has built that strategy. If you haven’t, I don’t know what you are doing with your life.

An APM, however, never looks at price. It looks at how the portfolio is behaving; the clustering of losses, the current drawdown velocity, the winning streaks, the structural regime. Tuning an APM is tuning *operation*, not memorizing history. You can’t curve-fit a thermostat. The absolute worst-case scenario of an over-tuned APM is a risk manager who is a little too impatient; not a fantasy.

The backtester I created for these APMs isn’t glamorous; it’s a vibe coded application that reads a raw file log and replays it. It is the software equivalent of a ball-peen hammer, but it works because the thing it is tuning is operation, not a curve.

#### The Lineup: Five Minds, One Stream

The foundation is set: 12 powerhouse child strategies—5 of which have already cleared $350K alone this year. The real experiment sits directly on top of them: **Five APMs, one shared signal stream, three weeks**.

The three *Hadiya* HMM variants return from [Wave 2](../2026-04-25-wave-2-is-over-and-the-best-performing/index.md), with v26 now carrying a per-group calibration pause it lacked last wave. Let’s look at the tape from the last run:

![](images/1e09333e-8e29-4e5f-a61d-61a932a7e566_916x265.png)

- **v25:** Made **$41,175** in four weeks, handily outperforming the raw child strategies and winning the cumulative race outright.
- **v24:** Came in at **$31,939** and was the most capital-efficient machine in the field with a Net-over-Drawdown of 1.12.
- **The Children:** Pulled in **$28,925** unfiltered.
- **v26:** Finished at **$9,685**—still the eccentric cousin who keeps showing up to family dinners, but surviving.

Two new minds join the cohort for Wave 3:

- **Contrarian:** Dynamically increases exposure into weakness instead of cutting it; the exact trade every trader claims they would put on, but almost never does.
- **Sentinel:** Makes no claim to edge at all. It features three strict circuit breakers and nothing else. It is a pure control case.

Five filtering philosophies, one signal stream, and a control built on the assumption that you are the most overconfident trader in the room and the macro regime is shifting right under your feet.

![](images/d6ba1c75-cd41-4254-ae24-50fa13143aba_1440x992.png)

The core question we are answering is simple: *Which philosophy holds up on live signals?* Is it HMM state detection, aggressive mean reversion, or pure damage capping? If pure damage capping keeps pace with the clever filters, then the clever filters aren’t earning their complexity.

### Final Thoughts

The point of all of this is what comes next: running the best strategies exclusively on the best APMs. I am actively testing seventeen different APM logic structures right now, and I will be sharing the survivors over the coming months. This cohort is just the beginning.

Five years. Three market regimes, one pandemic, and a tariff war later, the most important macro events were never the ones I prepared for. They were the ones that completely changed what “preparation” even meant. That is the entire reason an APM exists. I consider this experiment the culmination of that entire journey, built so you can leapfrog the years I spent learning this the slow way.

A few honest notes before the opening bell.

- *Claude Code* did a great deal of the heavy lifting as a vibe-coding assistant; we all know AI can be simultaneously brilliant and stupid, but this cohort would not exist in this form without it.
- The massive kinks for APMs are worked out. The small ones will inevitably surface mid-run the way they always do—usually at the least convenient moment—and I will fix them.
- The live dashboards are accessible via the links in the newsletter. Some views are clean; some still look like a Bloomberg terminal outage. They will improve as the run progresses.

We begin Sunday evening, May 17, right when the global session opens. The full 10-page guide includes: account creation, contract months, the complete child strategy table with every data series explicitly named, APM configuration, connection resilience requirements, and exactly what to watch for in the Output window.

If you are running alongside me, that guide is your starting point. The link below downloads the guide.

Questions, comments, concerns: send them in.

May your tape stay rhythmic, the breakouts run clean, and the momentum always move to your cue.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)

### To download the W3 Guide Click [here](../../../downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.pdf "source: https://drive.google.com/file/d/1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/view?usp=sharing") (updated 5/23/26)
