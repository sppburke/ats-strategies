---
title: 'I Finished 45th in NinjaTrader''s $400K Arena Cup: Here''s the Strategy I Used'
subtitle: It’s so simple you don’t even need automation.
date: '2025-11-18'
updated: '2025-11-18'
url: https://automatedtradingstrategies.substack.com/p/i-finished-45th-in-ninjatraders-400k
slug: i-finished-45th-in-ninjatraders-400k
post_id: 179256453
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1172
comments: 4
reactions: 6
description: It’s so simple you don’t even need automation.
cover_image: images/0e2d1cd1-3ac5-4ade-a650-4287be26ba06_2083x651.png
---

# I Finished 45th in NinjaTrader's $400K Arena Cup: Here's the Strategy I Used

*It’s so simple you don’t even need automation.*

> [Original post](https://automatedtradingstrategies.substack.com/p/i-finished-45th-in-ninjatraders-400k) · 2025-11-18 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is atypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m not just developing strategies—I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

The [NinjaTrader Arena](https://arena.ninjatrader.com/welcome/) is a free, risk-free, simulated futures trading competition series. It allows traders to compete against each other using virtual funds while trading in live CME market conditions. The flagship event—the Arena Cup Invitational—offered $400,000 in total prizes, making it the largest competition in NinjaTrader’s history.

All trading occurs in a **100% simulated environment** using virtual funds, so there’s truly no risk. Three qualifying rounds ran on October 20, October 27, and November 3, 2025. You could only qualify once. The final championship was **yesterday, November 17th.**

Each of the three qualifying rounds awards $50,000: 1st place earns **$8,000**; 2nd place receives **$2,000**; 3rd place gets **$1,000**; and, 4th-400th place each win **$100**. I came in 4th place in the October 27th qualifier, so I won $100.

**The Championship final awards are a different story.** The grand prize winner took home **$100,000**. Second and third place each received **$25,000**. Positions 4th-10th earned **$10,000** each. And people like myself who placed 11th through 300th received **$105** each (free dinner on Ninjatrader!).

In the first Challenge (October 27th) the day started out rocky, but by around 2pm I looked up and I was in 4th place. It was fairly uneventful. **Highest P&L didn’t break above $2,500.** Here’s [the final tally](https://x.com/NinjaTrader/status/1983200891378287045):

![](images/63ac78bc-84ac-4020-bba6-9ffe1fc0804e_1570x828.png)

*[Final Leaderboard](https://arena.ninjatrader.com/leaderboard/270/)*

The finals were a completely different beast. You’re no longer competing against 10,000 random participants—you’re up against the top 10% who already proved they could win. The skill level was noticeably higher. You could tell who was trading what just by looking at the leaderboard.

I climbed as high as 14th place around mid-afternoon. For a brief moment, I thought I might crack the top 10, but alas, the market had other ideas.

Final P&L: $3,954. Final position: 45th place, $105 prize.

Did it sting to drop from 14th? Absolutely. But here’s what I learned: **competition trading amplifies both the best and worst aspects of your strategy.**

![](images/3383a09b-159c-41a7-8797-73352f493fab_2584x766.png)

If anyone from NinjaTrader is reading this—thank you for putting on an incredible event. I had a blast. The structure was well-designed, the platform performed flawlessly under load, and the prize pool was generous. Can’t wait for the next one.

#### The Strategy: The Core Thesis

Okay, let’s talk about the actual strategy I used on both trading days. It’s so simple you don’t even need automation.

<!-- paywall-break: everything below was behind the subscriber paywall -->

This strategy is built on a single observation: **Monday futures markets tend to continue the overnight trend established from Friday’s close through Monday’s pre-market.**

1. **Familiarize yourself with the instruments available for the challenge.** This changed with every competition. For the November 17th Challenge, the instruments were:

   ![](images/256ef61b-a585-4aa8-bc58-d58fee438a3a_1600x436.png)

   Note the position limit (Go Max), and the different types of instruments used. Some are mini and others are micro.
2. **Capture The Overnight Reference (6:01pm EST Sunday)**

   1. When the futures market opens at 6:01pm EST, record the opening price for each instrument you’re considering. This is your reference point.

      I use NinjaTrader 8’s Market Analyzer for this. Create a workspace with all eligible instruments and add a column for “Net Change.” This will automatically calculate the change from the open.
   2. **The 9:20am Check (Monday Morning)**

      At exactly 9:20am EST (10 minutes before the regular trading session opens), check each instrument’s price against your 6:01pm reference.

      Ask one simple question: **Is the current price higher or lower than the overnight open?**

      - **Price is HIGHER at 9:20am** → Overnight bias is BULLISH
      - **Price is LOWER at 9:20am** → Overnight bias is BEARISH

      This gives you a clean directional thesis for each instrument.
   3. **If up at 9:20** → Go long  **at ~9:40:** Here’s where most traders mess up —they see the overnight trend and immediately jump in at 9:30am when the regular session opens. Don’t do that. Instead, wait 10 minutes. Let the initial volatility spike settle. Watch for a pullback to a resistance level (if going long) or a support level (if going short).
   4. **If down at 9:20**→ Go short  **at ~9:40: Why 9:40am specifically?** The 9:30am open often creates a false breakout or brief reversal. Institutional orders hit the market in the first 5-10 minutes, causing chop. By 9:40am, the initial order flow has cleared and the true trend reasserts itself. **You get a better entry price** and avoid getting shaken out by early volatility.

**What pullback levels should you wait for?**

- Previous 60-minute swing highs/lows
- Overnight session support/resistance
- Round numbers (especially on ES and NQ)
- Previous day’s close

#### What About Position Sizing

This is critical: **use the maximum position size allowed for each instrument.**

Why? Because this isn’t real trading. It’s a competition where P&L is your score. The risk that would normally constrain your position size doesn’t exist here—your account can go to zero and it costs you nothing.

In both competitions, I had positions across multiple instruments simultaneously. Each was sized to the competition maximum. In real trading, this would be insane. In competition trading, it’s table stakes.

#### The Exit Strategy: Let It Ride (Mostly)

Here’s where my approach diverges sharply from normal trading, and it’s important to understand why.

**In Your Real Account:** You’d have a defined stop loss (probably $1,000-$2,000 max risk per trade) and a profit target based on reward-to-risk ratios.

**In The Competition:** Forget all of that. This is Groundhog Day. There is no tomorrow. When the market closes at 4:00pm EST, the competition ends and your account resets. Every dollar left on the table is a point you didn’t score.

#### What’s Next?

I’m already looking forward to the next NinjaTrader Arena competition. If you’re a subscriber here and you participated, I’d love to hear about your experience—what worked, what didn’t, and what you learned.

For those who couldn’t participate, NinjaTrader has hinted at making this a recurring series. Keep an eye on their announcements.

---

**Questions about this strategy or want to discuss competition trading approaches?** Feel free to reach out: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

Until next time,\
Celan

---

💬 [4 comments](comments.md)
