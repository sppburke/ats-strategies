---
title: Mudder Report & ATS Alerts Update
subtitle: Crazy week last week. Crazy week ahead. The sharks are out!
date: '2025-10-12'
updated: '2025-10-19'
url: https://automatedtradingstrategies.substack.com/p/mudder-report-and-ats-alerts-update
slug: mudder-report-and-ats-alerts-update
post_id: 175908057
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- mudder report
wordcount: 1024
comments: 0
reactions: 3
description: Crazy week last week. Crazy week ahead. The sharks are out!
cover_image: images/296cf9df-cc25-4c90-a88d-7ad091f6416b_360x640.gif
---

# Mudder Report & ATS Alerts Update

*Crazy week last week. Crazy week ahead. The sharks are out!*

> [Original post](https://automatedtradingstrategies.substack.com/p/mudder-report-and-ats-alerts-update) · 2025-10-12 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

### Q4 Forward Test: Week 3

Well, this is the start of Week 4 of the Q4 Forward Test. Before talking about what to expect in Week 4, let’s discuss what happened in Week 3.

Three weeks into Q4 and we’re up $45K.

![](images/c09e22cb-8ae7-46c0-afbe-6c64c570296b_2150x816.png)

<!-- paywall-break: everything below was behind the subscriber paywall -->

But that includes Wednesday and Friday, which were poor performers in Q3. If I remove Wednesday and Friday in Q4, like I said I was going to do this quarter, I’m down $30K.

![](images/cc6a5307-34a6-4451-9aed-4039056b4d38_2156x580.png)

**Lesson: Conditional and/or observable states (like day of week) are not persistent.** If you read my [last post](../../ats-research/2025-10-10-hidden-states-found-part-3/index.md), you already know what I’m going to do about it. I’ll provide a quick preview in a moment, but first here’s a list of performance by strategy:

![](images/e60ba591-90e1-4e84-8e72-0714bc903600_1956x692.png)

Considering the wild ride last week, Q4 Forward Test strategies held up quite well.

Unlike most of the strategies in the Q4 Forward Test, except for Strategy 54, the strategies in last week’s ATS Alerts performed **horribly,** especially on Friday. Here’s a breakdown:

![](images/37a356ac-89a1-47f1-9a05-df3c4280dc2b_1100x670.png)

- **With Friday**: -$151,535 (DISASTER)
- **Without Friday**: -$36,675 (Still bad but manageable)
- **Friday Alone**: -$114,860 (76% of all losses!)

Changes must be made.

#### Updates to The Forward Test & Alert System

Over the next two weeks I’ll be switching over to an HMM approach for **both** the Forward Test and Alert System. I haven’t quite figured it all out yet, but you’ll be the first to know.

I DID run the HMM approach on Forward Test Data (trained on data dating back for 1 year) and the findings were very interesting.

Here’s a table that compares the daily trades from the Q4 Forward Test over the last 3 weeks with what it *would have been* if I used HMM.

![](images/85bfff47-ebc2-49d6-868a-1efce68d6d36_1248x884.png)

The HMM approach (Scenario B) would have made slightly more in profit, but on a fraction of the trades. It’s also important to note that while the current approach (Scenario A) is almost the same as HMM on profit, the bulk of that profit comes from one day.

- Scenario A (current approach):

  - Trade always-on→ $45,840 in 3 weeks
  - Without Friday, October 10 → -$30K
  - I’m too scared to scale this
- Scenario B (HMM approach):

  - Consistent gains across most days
  - Confident to scale
  - Trade State+Session with 3x confidence → $141,281 in 3 weeks

We’ve got some crazy weeks ahead so it’s a great time to stress test/compare this new approach. I look forward to sharing results with you.

#### The Weeks Ahead…

The government shutdown began on October 1, 2025 and is now extending into its second week with no clear resolution.

The September CPI report was originally scheduled for October 15, but has been delayed to October 24 at 8:30 AM ET due to the shutdown. The BLS is bringing “staff” back specifically to complete this report (needed for Social Security), but I have to wonder why calculations like this require a staff…I digress.

**Bottom line for trading:** We’ll get CPI data on Oct 24 (not Oct 15), PPI is uncertain, but the FOMC, which operates independently of the **federal government**, is not affected by government shutdowns and the meeting is still scheduled for Oct 28-29. It’s hard to envision a world where we don’t get another rate cut.

Of course we also need to talk tariffs. Unless you’re under a rock, you know Trump announced that he will impose an additional 100% tariff on Chinese goods, on top of existing tariffs, starting November 1. The 10/10 announcement caused a sharp market selloff: Dow fell 878 points (1.9%), S&P 500 down 2.7%, Nasdaq down 3.5%. And the fun ain’t over because on 10/14 (Monday), two major tariff implementations take effect:

- 25% tariffs on kitchen cabinets, bathroom vanities, and upholstered furniture
- 10% tariffs on softwood timber and lumber

**Bottom line for trading:** October 14 is the big date this week, and markets will be watching closely for any Supreme Court news and reactions to the new tariffs.

#### Some Perspective

October is notorious for a crash or two: Black Monday in 1987 took **~2 years** to fully recover, while 2008 took **~4-5.5 years**. And I wouldn’t be surprised if we have a continuation of 10/10 tomorrow. But on the whole, this is different. This sell-off was driven by policy and will likely mimic what happened in April.

Back in April when the initial tariff announcements were made, the S&P 500 fell 11% in just 2 days (April 2-4), and about 12% within 4 days. When Trump announced a 90-day pause on tariffs on April 9, the S&P 500 surged 9% in a single day; its largest one-day gain since 2008. By May 2, the S&P 500 closed above its April 2 level, so it essentially took ~**30 days** to recover. By May 13, the S&P 500 turned positive for the year; **41 days** after the crash began.

---

This is an evolving process so please let me know if you have any questions/concerns/comments. Thanks to all of you that have offered help over the past week. It is greatly appreciated.

These are fun times. The waves are huge, but the sharks are out.

Trade well.

Contact Celan: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

####
