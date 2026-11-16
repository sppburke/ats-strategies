---
title: 'Mudder Report Update: 2024 Q4 Forward Test (week ending 11_08)'
subtitle: One strategy in particular is dominating the race.
date: '2024-11-11'
updated: '2024-11-11'
url: https://automatedtradingstrategies.substack.com/p/mudder-report-update-2024-q4-forward-b7d
slug: mudder-report-update-2024-q4-forward-b7d
post_id: 151502075
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Live Test
- Forward test
wordcount: 803
comments: 0
reactions: 0
description: One strategy in particular is dominating the race.
cover_image: images/21be214e-2551-48c1-b79c-5a89d132f37a_1456x742.webp
downloads:
- file: downloads/gsheet/q4-2024-forward-test-subscribers-dead__1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/Q4 2024 Forward Test (Subscribers) - DEAD.xlsx
  source: https://docs.google.com/spreadsheets/d/1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/edit?usp=sharing
- file: downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/AI6and9LongShort.zip
  source: https://drive.google.com/file/d/1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/view?usp=sharing
---

# Mudder Report Update: 2024 Q4 Forward Test (week ending 11_08)

*One strategy in particular is dominating the race.*

> [Original post](https://automatedtradingstrategies.substack.com/p/mudder-report-update-2024-q4-forward-b7d) · 2024-11-11 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

---

### The 2024 Q4 Forward Test Portfolio

Let's dig into how ATS strategies are performing quarter over quarter. I've started including both Q3 and Q4 results side-by-side for better perspective on strategy evolution. I believe this gives clearer signals about which strategies are maintaining their edge. Let me know if you'd like to see additional metrics in future updates. **Subscribers**, you'll find a link to a detailed spreadsheet with parameter settings for each strategy variation at the bottom of this post.

---

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

![](images/21be214e-2551-48c1-b79c-5a89d132f37a_1456x742.webp)

The ATS Q4 Forward Test is tracking approximately 63 strategy variations built from about 20 core strategies. A "strategy" is like the base trading architecture, while "variations" are different configurations of that same architecture. These variations might target different instruments, timeframes, or execution rules. Some calculate on bar close, others on each tick. Some use dynamic position sizing, while others maintain fixed size. Every tweak creates a new variation.

The Q4 **Forward Test** is running a diverse mix of strategies. We've got:

- Long-only strategies
- Metal-specific strategies
- Equity-focused strategies
- Scalping approaches
- High win-rate systems
- Time-based entries
- Momentum-driven strategies
- AI-generated systems

What I'm really hunting for are strategies that stay robust across multiple variations—those are the ones worth keeping in our arsenal. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for a list of all strategies. *Note: not all strategies have been forward tested.*

For those new to ATS: the key difference between a backtest and a forward test is the data quality. Forward tests run on live data through **simulated accounts**, which gets us closer to real trading conditions than historical data. For a quick tutorial on how to build your own forward test, click on the title below.

> **[How To Set Up Your Own Forward Test](../2023-12-17-updated-how-to-set-up-your-own-forward/index.md)**  — Automated Trading Strategies, 2023-12-17
>
> Important: There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. Backtests are based on historical data, not real-time data so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live,

It’s important to understand that all strategies chosen for Q4 (except for new strategies) were selected because of their performance in previous quarters.

I'm targeting even better performance for Q4, and here's why:

- We've cleared out the most volatile strategies—especially those with loose command structures that got caught in Q3's sell-off.
- Our position sizing is now calibrated based on overall strategy robustness rather than single-factor performance.
- We've added 14 new variations, built from our top-performing Q3 strategies

Now, let's zero in on our Q4 results so far. One strategy in particular is dominating the field.

<!-- paywall-break: everything below was behind the subscriber paywall -->

### Quick Forward Test Update:

In total, the portfolio is up $78K in Q4. Strategy variation 83b is the clear front-runner.

![](images/89890bfa-612b-49d7-9b32-74396e7ed9ff_827x1651.png)

Strategy 77 finally made some trades.

I’ve decided to leave in all strategies instead of removing the worst performers for transparency, but if this were a live test, I would have removed the following strategy a few weeks ago:

![](images/3d9b57cd-52b6-471a-b6df-7d02ab9c72d7_1452x56.png)

This was a new strategy variation that was only added in Q4 based on the robustness of the Strategy 32 series in Q3. Today, it is the worst performing strategy in the portfolio **by far**. This is a great example of how important it is to test strategies for multiple quarters.

If we just remove the worst performing strategy above, it brings the total portfolio to a net profit of $142K. If I remove the entire Strategy 32 series, it brings the total portfolio to $149K.

We’ve still got 7 more weeks to go before the end of the quarter. I’m gathering a lot of good information for the Live Test in January. At this point, it looks like Strategies 83, 84, 44b (30 min), 77, AI Strategy 9 (long and short), and 40rev (YM) are doing well enough to run.

Fun times!

Got questions, suggestions or insights to share?

Direct email: AutomatedTradingStrategies@protonmail.com

---

### Click [here](../../../downloads/gsheet/q4-2024-forward-test-subscribers-dead__1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/Q4%202024%20Forward%20Test%20%28Subscribers%29%20-%20DEAD.xlsx "source: https://docs.google.com/spreadsheets/d/1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/edit?usp=sharing") for the Q4 2024 Forward Test

### Click [here](../../../downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/AI6and9LongShort.zip "source: https://drive.google.com/file/d/1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/view?usp=sharing") for AI Strategy 6 & AI Strategy 9 Long and Short Leg (2 new strategies added to the Q4 Forward Test)
