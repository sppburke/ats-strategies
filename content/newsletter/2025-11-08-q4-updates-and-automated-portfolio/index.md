---
title: Q4 Update & Automated Portfolio Managers
subtitle: 'We''re Gearing Up For Live Test #2'
date: '2025-11-08'
updated: '2025-11-08'
url: https://automatedtradingstrategies.substack.com/p/q4-updates-and-automated-portfolio
slug: q4-updates-and-automated-portfolio
post_id: 178175622
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1483
comments: 0
reactions: 3
description: 'Gearing Up For Live Test #2'
cover_image: images/3d448a1f-34d0-4ac2-8a00-dc9114a17521_1638x1452.png
---

# Q4 Update & Automated Portfolio Managers

*We're Gearing Up For Live Test #2*

> [Original post](https://automatedtradingstrategies.substack.com/p/q4-updates-and-automated-portfolio) · 2025-11-08 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly:

[AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

![](images/b0d80042-378c-43e8-bf33-e91c1e960105_1024x1024.webp)

A lot has happened over the last three weeks so I thought I’d give a quick update. Not only am I changing VPS providers (you can read more about that [here](../2025-10-23-cutting-my-vps-bill-while-getting/index.md)), but I’m trying to apply some of the portfolio management techniques we’ve discovered over the last six months to the Q4 Forward Test. I am most excited about a group of portfolio management methods that achieved 1,785% improvement over baseline.

I’m still working on adding strategies to the Incubator. The hope was to finalize the process in Q4, but now the priority has shifted to building the best Automated Portfolio Managers.

Why the shift? [HMM](../2025-10-31-automated-trading-strategy-104-hmm/index.md).

HMM showed that there was a way to make informed decisions about which strategies to trade in a portfolio that yielded 1,785% improvement. And the results are so impressive that I decided to push the original time line out a bit so I can get these Portfolio Managers up and running. A walk-forward analysis on historical data is one thing, but I want to see if this *really* works on live data.

These are truly exciting times!

#### Automated Portfolio Managers

I’ve been hyped on the idea of creating Agentic and/or Automated Portfolio Managers (APMs) for a few months now, but couldn’t figure out the best approach. The first challenge was creating the “brain”, the second was designing the most efficient process or architecture —the “body”.

After many iterations of different set-ups and countless hours spent building, testing and rebuilding set-ups, I finally found a system that works. It’s easy to scale and less complicated than any other architecture. What’s more, it allows the APM to update in real-time **which is important.**

Why is this important?

The walk forward analysis that I conducted—the one that created the 1,785% improvement over baseline—was based on an update **frequency of 50 trades**. That means the model updated thresholds every 50 trades. It’s important to note that you can go a month without updates and still achieve a measurable improvement over baseline, but if you can figure out a way to pull it off in real-time without the use of an API or some other universal configuration file, it will not only improve performance and accuracy, but save time.

What else improves performance and efficiency?

I’ve been looking at various HMM feature sets, some are novel (% pullback), others not so much (Sharpe ratio). I’ve also been exploring the use of more or less states. So far seven is the sweet spot for the forward test (using 1 year of historical trade data). There are also additional risk management applications that can increase the confidence level of trades. I am currently testing the use of expected value in this way.

Here are some other design decisions to be mindful of:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- Architecture: Portfolio Manager vs. Embedded— I prefer an external PM over an embedded decision logic within each strategy.
- Config Files: External vs. Parameters—I prefer internal parameters. This is only possible with real-time updates.
- Learning: Fixed Period vs. Pre-Population—I’ve got both learning methods running so we’ll see which one achieves optimal performance first.
- State Calculation: Window Size—I’ve got both 30 and 200 window sizes running as variations in the test.
- Filtering Criteria: PF Threshold vs. Confidence Weighting—testing both methods.
- Confidence Weighting: Static vs. Dynamic—testing both as well as a hybrid.
- Minimum Sample Size: 5 Trades vs 20 trades per strategy—testing both, but this is dependent on the strategies within the portfolio. I might change minimum sample size to avg trade per month.
- Logging: What to Track? EVERYTHING—I’m in overkill mode right now. Helps with debugging.

Testing one of these configurations on a portfolio of strategies is hard enough, but how do you assess each one in real-time without overloading your system and spending all of your time facilitating updates? Can you imagine having to create a new strategy every time you wanted to test a new portfolio management concept? This is what I did for [Strategy 104](../2025-10-31-automated-trading-strategy-104-hmm/index.md), and I was about to do it for all strategies in the portfolio until I realized there was a much better option. I’m going to share that *option* with all subscribers next week along with a download of the APM. I’ll also share the first week of live performance. It will be an update not only on the strategies in the Forward Test, but on various APM strategies.

The system is currently live and running three different APMs. One system is populated with the last 200 trades; another is a learning-hybrid, and the other is full learning. The two learning APMs will take some time to reach the trade threshold.

I’m also proud to say that I set the entire system up myself this time, which took a LOT more effort, but it needed to happen. The good news—I can answer more of your questions directly. The bad news—I’m still working out the kinks.

The goal is to be ready for another Live Test in January with these PMs at the wheel. Unlike the first Live Test, it will be truly automated. I think we’re on a trajectory to meet that goal.

#### Final Thoughts…

I began this with what seemed like a straightforward concept: implement HMM filtering for all strategies in the forward test. I initially built a system where each strategy independently tracked its own trades, calculated its own state, and made filtering decisions in isolation. It was functional and would have improved performance, but based on testing, the original walk forward analysis was stronger. This is the analysis that treated all strategies as ONE portfolio, tracking 200 combined trades with a single shared state.

So I had to completely redesign the system so the results would match the +1,755% test results. However, it required each strategy to implement complex OnExecutionUpdate logic: tracking entry prices, calculating profit/loss, and manually logging trades. While this matched the walk forward analysis, it meant 15-20 minutes of careful coding per strategy, with plenty of room for error. The APM I’m going to share with you next week circumvents all of this.

I’m also making the transition to a new VPS located in Aurora, Illinois and will be comparing it to the one located in Chicago. Both systems are running concurrently. I’ve already noticed a few small differences in 1) timing of trades, 2) avg price of trades and 3) slippage (including missed trades). The most noticeable differences are from strategies that are tick based. I’m looking forward to seeing how the Aurora based system handles high win rate and scalping strategies, especially those strategies that update on each tick. I will continue to update you on any developments.

#### *Pipeline & Housekeeping*

I have a few things in the pipeline I wanted to share:

- I’m working on re-tooling the Alert system and will provide an update on that in the coming weeks.
- Look for a strategy called “The Cat”. It is meant to be a compliment to “The Dog”.
- The first part of 2026 will be dedicated to the HMM Live Test and then in Late 2026 I’m going to start sharing surveys of a new and emerging landscape—the **DeFi world**—especially stablecoins. Trump’s [Genius Act](https://www.whitehouse.gov/fact-sheets/2025/07/fact-sheet-president-donald-j-trump-signs-genius-act-into-law/) has unleashed this market, which is already competing with banks for deposits. **Personally, I think this is the real reason the Fed is lowering rates.**

As for housekeeping, I want to say thank you to everyone who has donated to the Yancy County Humane Society. If you’ve had any difficulty making a donation, please let me know and I will help. It means everything to the animals and the amazing caretakers of the shelter. Thank you!!!

Contact Celan: AutomatedTradingStrategies@protonmail.com

You can also reach me directly via Substack’s [direct messaging](https://automatedtradingstrategies.substack.com/chat) service.

Questions, comments, suggestions? Do you have any ideas about automating portfolio management and/or the selection process? Please let me know.
