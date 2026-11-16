---
title: 'Wave 4, Week 1 Results: Q3/Q4 Forward Test Lost Money, But The APMs Made $35,962 From The Same Signals'
subtitle: Cary Conformal Leads The Pack Up $15K
date: '2026-07-25'
updated: '2026-07-25'
url: https://automatedtradingstrategies.substack.com/p/wave-4-week-1-results-q3q4-forward
slug: wave-4-week-1-results-q3q4-forward
post_id: 207910077
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- Auction Translator
- Auction mechanics
- Order Flow
wordcount: 1485
comments: 0
reactions: 7
description: Cary Conformal Leads The Pack Up $15K
cover_image: images/0052995f-9055-4d38-abee-df5d1ed011e2_1672x941.png
downloads:
- file: downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html
  source: https://drive.google.com/file/d/1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/view
- file: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/W4_ForwardTest_Package_v4.zip
  source: https://drive.google.com/file/d/1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/view
- file: downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/W4_Dashboard_v1.zip
  source: https://drive.google.com/file/d/1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/view
---

# Wave 4, Week 1 Results: Q3/Q4 Forward Test Lost Money, But The APMs Made $35,962 From The Same Signals

*Cary Conformal Leads The Pack Up $15K*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-4-week-1-results-q3q4-forward) · 2026-07-25 · Strategy Descriptions · paid subscribers

***Important:** ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live. Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading. Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation. There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.*

If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

Wave 4 started last Sunday at 5pm Central. By 5:00:01, one second into the session, the first automated portfolio manager had already made its first trade.

One week says almost nothing about whether any of these edges are real. What it does confirm is that the machine works: every manager monitoring, every trade tagged and auditable. It’s safe to say the APM plumbing is installed.

A quick reminder on what an APM is: an APM is an automated portfolio manager that sits above your child strategies and decides which of their signals to act on and which to let pass. In some cases, it is selecting, in others it is filtering.

Here’s the complete scoreboard for week one, Sunday’s open through Thursday:

![](images/7b380286-f746-479c-aa2e-407d85cea694_1245x827.png)

Six of nine managers finished the week positive. Every single one traded: no dead accounts, no manual intervention, and every copy that fired reconciled cleanly. Cary Conformal leads by a wide margin, with three of the four Hadiyas right behind, though one week of standings is just one week of standings.

Nine managers, each one built to impose a logic the raw strategies don’t have on their own. Here’s the cast:

![](images/0052995f-9055-4d38-abee-df5d1ed011e2_1672x941.png)

The 46 children are the intermittent alpha portfolio. This is the first quarter I’m using the Forward Test as the child strategies for the APMs.

Only 27 of the 46 children traded at all this week. The other 19 stayed dark. Sans management, the Q3/Q4 portfolio finished down $5,227. That’s the first question this quarter puts on trial, and week one answered it in the red.

The nine managers are the second experiment. Each one sees the same trades from the same 46 strategies, then decides what to keep and how to exit.

Every APM cleared the raw book this week, which sounds impressive until you remember that clearing a book that lost money is a low bar. The sharper question is who actually made money. Here’s a look at the Q3/Q4 portfolio compared to all nine APMs.

![Beating the Book: week one net P&L, nine managers ranked against the raw Q3/Q4 Portfolio](images/d95d5db1-5143-46c1-b063-5fae33be6849_2700x1600.png)

And here’s a closer look at the win rate, trade count and equity curve for the top three performers:

![](images/5c24978c-8e06-453c-9ec0-e5c2dd4764a2_3056x600.png)

Inside the Hadiya (HMM based/loss detection) line, the succession story is strong. v24, the original workhorse, finished the week red at −$3,035, while v25, v26, and the side-aware Hadiya27 all ran green, with v27 out front at +$9,186. Whether that’s noise or the line genuinely evolving its oldest version is exactly what we shall see in the coming weeks.

A handful of strategies in the child portfolio did real work.

![](images/ebb61cf4-8222-4d01-9112-7a363d79482a_3034x585.png)

Strategy 132 led at +$6,540 on 46 trades, Strategy 104 made +$4,190 on ten trades, and 134, one of the incubator class, took a single trade all week for +$3,550. See below for a download that shows how all strategies performed last week.

<!-- paywall-break: everything below was behind the subscriber paywall -->

#### Why Your Board Might Not Match Mine

I think it’s worth laying out every reason your numbers can come out different from mine, even when we’re running the same experiments off the same signal stream.

- **Which experiments you’re running.** The board above is all nine managers. If you’re running a subset, or only the children, your totals won’t line up with mine by design.
- **Fills and slippage.** Same signal, different fill. Your broker, your data feed, and the moment your platform acts on the trade all move the entry and exit a few ticks, and those ticks compound over thousands of trades.
- **Contracts and sizing.** If you’re on micros, or a different contract count than I am, every P&L figure scales with you, not me.
- **Commissions.** Every figure on this board is gross, with no commissions taken out, because these are sim accounts and the fee columns come through empty. Your fee schedule comes out of your net, not mine. The managers that trade the most are the ones this moves furthest, and this week that’s Tessa and Tracy at more than 1,500 trades each.
- **Uptime.** These copy and execute only while your platform is running. A disconnect, a missed restart, or a rollover you handled differently, and you’ll be short a trade I caught or holding one I skipped.

One strategy did break its schedule, and if you’re running the book you’ve probably already seen it: Strategy 106, on both its metals deployments, kept trading after its window closed, including through the overnight. The window is in the code and the start honors it to the second. The shutdown was the problem.

Here’s what was wrong. 106’s aggregator works out a net desired position and moves toward it. When the window closes, that target becomes zero. NinjaTrader’s managed entry orders reverse an opposite position rather than flatten it, so a target of zero was never reachable. Instead of going flat at the close of its window, 106 sat flipping between long and short two contracts at a time, all night, on its 33-minute cadence. Across the week that’s 307 out-of-window trades and about −$3,874 of churn.

The patch (which is available for downloadload below) went into both 106_A and 106_B on the 22nd. When the target is flat, the aggregator now exits the position outright and stops, instead of falling through to the entry logic that was trying to net its way to zero. Non-zero targets still adjust the way they always did.

I’m excluding 106’s out-of-window trades from the book’s scoring, since they came from the bug and not the strategy. That’s the whole difference between the raw book’s all-in −$9,101 and the −$5,227 the scoreboard shows.

Everything else checked clean against the schedule.

#### New: A Live Dashboard

The Dashboard is available for download below. It reads your own NinjaTrader database and rebuilds itself every 5 minutes: every strategy’s trades, win rate, profit factor, equity curve, today’s and this week’s P&L, open positions with live floating P&L, plus the full APM section with its own leaderboard, since the managers are the main event.

Nothing leaves your machine. It’s the exact tool I use to watch the test machine, the same view you saw in this post’s screenshots.

Here’s a static version of the dashboard: [Wave 4 Week 1 Dashboard](../../../downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live%20Strategy%20Book.html "source: https://drive.google.com/file/d/1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/view"). Download it and then click on the downloaded file for the html. Remember, this is a static file. To see ***your*** updated dashboard you must follow the steps below.

#### 106 Patch & Dashboard (one pass, ~5 minutes)

Two updates this week (the **106 fix** and the **new dashboard**), but done in this order it’s a single pass with **one compile**. Leave NinjaTrader running the whole time.

1. **Download both files first:**

   1. [The Updated Open Strategy Package](../../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/W4_ForwardTest_Package_v4.zip "source: https://drive.google.com/file/d/1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/view") (same link as always, now containing the 106 fix)
   2. **[W4_Dashboard](../../../downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/W4_Dashboard_v1.zip "source: https://drive.google.com/file/d/1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/view")**
   3. Unzip both.
2. From the **Strategy Package**: only two files changed, `Strategy106_A_Enhanced.cs` and `Strategy106_B_Enhanced.cs`. Copy just those over your existing 106 strategies (or copy everything and overwrite, same result) into the Strategies folder: `Documents\NinjaTrader 8\bin\Custom\Strategies\`
3. From the **W4 Dashboard** zip: copy **ShowcaseFeed.cs** into the same Strategies folder: `Documents\NinjaTrader 8\bin\Custom\Strategies\`
4. **One compile:** open the NinjaScript Editor once. It compiles everything you just copied.
5. **Go to the Strategies tab:**

   1. **Disable, then re-enable** the two 106 strategies (they keep running the old code until restarted, and this step is the fix).
   2. **Add ShowcaseFeed on NQ (1-minute on a Sim101 or demo account) and enable it**, exactly like your other strategies. **It trades nothing**; it feeds your open positions and floating P&L to the dashboard. Skip it and the dashboard still works, but shows closed trades only.
6. **Double-click** `RUN_SHOWCASE.bat` in the **W4 Dashboard** folder. Your browser opens: http://localhost:8080
7. This is your Dashboard, live, refreshing every 5 minutes.

If you have any question, comments or concerns, please contact me here: Celan at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)
