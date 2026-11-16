---
title: 'Mudder Report: 2024 Q4 Forward Test Update '
date: '2024-10-14'
updated: '2024-10-28'
url: https://automatedtradingstrategies.substack.com/p/mudder-report-2024-q4-forward-test
slug: mudder-report-2024-q4-forward-test
post_id: 150152994
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Live Test
- Forward test
wordcount: 1049
comments: 0
reactions: 0
description: 'Important: There is no guarantee that ATS strategies will have the same performance in the future.'
cover_image: images/21be214e-2551-48c1-b79c-5a89d132f37a_1456x742.webp
downloads:
- file: downloads/gsheet/q4-2024-forward-test-subscribers-dead__1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/Q4 2024 Forward Test (Subscribers) - DEAD.xlsx
  source: https://docs.google.com/spreadsheets/d/1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/edit?usp=sharing
- file: downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/AI6and9LongShort.zip
  source: https://drive.google.com/file/d/1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/view?usp=sharing
---

# Mudder Report: 2024 Q4 Forward Test Update 

> [Original post](https://automatedtradingstrategies.substack.com/p/mudder-report-2024-q4-forward-test) · 2024-10-14 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

![](images/21be214e-2551-48c1-b79c-5a89d132f37a_1456x742.webp)

> ### The 2024 Q4 Forward Test Portfolio

The following **forward test results** compare Q3 results with Q4 in a side-by-side chart. Since forward test strategies are selected based on prior quarter performance, I wanted to start using the prior quarter as a reference point so you will see both Q3 and Q4 performance in the most recent metric update. Let me know if you have any other suggestions in terms of data points and presentation.

The Q4 Forward Test has ~63 strategy variations based on ~20 strategies. Just to make sure we’re on the same page, a “strategy” is the command structure, but that command structure has many different “variations”. Those variations can pertain to any instrument for any chart. It may involve a different set of parameters or bar frequency. It may calculate on bar close or on each tick. It may have dynamic position sizing or trade the same size every trade. Each of these variations can be applied to the same strategy. Those strategies that perform well across variations are considered stronger or more *robust*.

![](images/5aa5e727-d6aa-4dfd-97da-e31a7d252fdd_1658x238.png)

*[MultiCharts](https://www.multicharts.com/trading-software/index.php/Strategy_Robustness)*

I like this definition from MultiCharts. In particular, because it assumes that **backtests** are the only way to test a strategy before “real” trading. This is a common misconception. Instead, we’re using **forward tests** to analyze robustness, which I believe lends greater credibility to results. Again, the hope is to use these forward test results to develop the best strategies to use in the next Live Test in January and I think using forward tests gives us better and more reliable data.

Here’s a look at the strategies in the Q4 Forward Test Portfolio.

![](images/3e7ef277-71d9-4bad-85dd-06206fca0111_1524x1964.png)

*Roll is set to follow volume. Q4 roll for equities was on 9/19/24,.*

The first column is the Strategy, the second column is the instrument, and the third column is the data series to run the strategy on. These columns are followed by net profit, gross profit, gross loss and profit factor **based on Q3 forward test data.**

In total, without taking new strategies into consideration, the Q4 Forward Test Portfolio would have made $249,337 in net profit in Q3, with a gross profit of $383,013 and gross loss of -$114,954, resulting in an overall profit factor of 3.33. I believe the Q4 Forward Test Portfolio will be **less volatile and more profitable for the following reasons:**

1. most highly volatile strategies, especially those with “looser” command systems, blew up in Q3 because the market was highly volatile. These strategies have been eliminated from the Q4 Forward Test Portfolio.
2. sizing logic is based on the strength or robustness of the strategy rather than a single variation or factor.
3. there are 14 new strategy variations based on those strategies that performed well in Q3.

Let’s get into the results we have so far for Q4.

<!-- paywall-break: everything below was behind the subscriber paywall -->

In total, the portfolio came in flat to negative. A new variation of Strategy 32 accounted for ~$31K in losses. The instrument QO (e-Mini Gold) also performed poorly. Without these losses, the portfolio would be up roughly ~$35K.

![](images/1af18f59-aa99-4d1b-b7ae-aa859c4bfd8b_2048x1487.png)

For instruments, the big winner is RTY, up $14K so far. YM and HG are also doing well.

Quick question for you. Should I remove the new variation of Strategy 32 and QO from the Q4 portfolio?

> **Poll:** Should I remove the new variation of Strategy 32 and QO or leave them in?
>
> - No, keep both.
> - Yes, remove both.
>
> 3 votes · published 2024-10-14

The top 5 performing strategies so far are as follows:

![](images/9611e29f-702a-436f-bd74-856ea8d0e83f_909x208.png)

- SimAccount84_RTY87min_TTFT made $5K and had a profit factor of 23.66 in Q3, so I increased the position size this quarter.
- SimAccountAIStrategy9LongandShort_NQ36min is a new strategy. One of only two AI generated strategies included in the Q3 portfolio, AIStrategy 9 performed well in Q3, but only had one long leg. This quarter a short leg was added to the strategy. Both variations of the strategy are new and both performed well, however, the 36 min variation performed better in terms of net profit. As an added note, the long leg version of AI Strategy 9 (36 min) is one of the ***worst*** performing strategies in Q4. We’ll see how the rest of the quarter shakes out.
- Strategy 44 is a mainstay in the top 10. Variation 44b is the *synthetic,* high-win-rate version of Strategy 44, which is to say it has a tight stop and a very loose stop loss. All three versions of this strategy are performing well in Q4 so far. They all performed well in Q3 so the position size was increased this quarter as well.

  - The most important metric to be mindful of with any high win rate strategy, especially those with a loose stop loss, is the MAE. Here’s a snapshot of the max MAE for all three 44b variations so far. As you can see, the account value dropped significantly at times even though drawdown is $0.

    ![](images/8747c9c3-a3b1-43a2-8397-72d9c84a2a1f_1068x176.png)

Honorable Mentions go to the following:

- SimAccount40_reve_YM33min (Strategy 40 in reverse)
- SimAccount4c_HG82min_39
- SimAccount83b_ES87min
- SimAccount83b_NQ_79min
- SimAccount84_RTY87min_TTFT
- SimAccount84_M2K37min_TFTT
- SimAccount83c_YM73min_14141
- SimAccount83c_YM78min_14141
- SimAccount83c_RTY_63min_14141

It’s important to remember that we’re only a few weeks into Q4 so you have to be careful with these results. To better understand the strategy’s performance, it’s important to compare to the previous quarter, which is why I’ve included Q3 in the performance results. The chart is a little busy, and certainly takes more time to update, but I think it provides a better visual for decision making. You can view the full Q4 portfolio [here](../../../downloads/gsheet/q4-2024-forward-test-subscribers-dead__1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/Q4%202024%20Forward%20Test%20%28Subscribers%29%20-%20DEAD.xlsx "source: https://docs.google.com/spreadsheets/d/1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/edit?usp=sharing").

If you have any questions, comments or recommendations, please reach out by responding to this post or emailing at:

AutomatedTradingStrategies@protonmail.com.

---

### Click [here](../../../downloads/gsheet/q4-2024-forward-test-subscribers-dead__1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/Q4%202024%20Forward%20Test%20%28Subscribers%29%20-%20DEAD.xlsx "source: https://docs.google.com/spreadsheets/d/1rQwJQpvTkz_64ylFPI0xTEkh3rCxihqLV2XlArrPpTY/edit?usp=sharing") for the Q4 2024 Forward Test

### Click [here](../../../downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/AI6and9LongShort.zip "source: https://drive.google.com/file/d/1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/view?usp=sharing") for AI Strategy 6 & AI Strategy 9 Long and Short Leg (2 new strategies added to the Q4 Forward Test)
