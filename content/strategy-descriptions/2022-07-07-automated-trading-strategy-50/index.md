---
title: 'Automated Trading Strategy #50'
subtitle: 'Strategy 50 is our first portfolio strategy. You can also trade each contract on its own. Within the portfolio, ES and YM have the highest profit factor at 8.61 and 11.57, respectively. '
date: '2022-07-07'
updated: '2023-04-07'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-50
slug: automated-trading-strategy-50
post_id: 62820429
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '50'
wordcount: 2774
comments: 0
reactions: 0
description: Strategy 50 is our first portfolio strategy. You can also trade each contract on its own. Within the portfolio, ES and YM have the highest profit factor at 8.61 and 11.57, respectively.
cover_image: images/2c40b8ae-1156-426d-a1f7-cc0f5600bf38_1439x803.png
downloads:
- file: downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/Copy of Strategy 50.zip
  source: https://drive.google.com/file/d/11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/Copy of Strategy50_Reversed.zip
  source: https://drive.google.com/file/d/1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-50-original__1hgoVzpjTgwYbtuNtzrWd1zP0oj3zaM_D/Copy of Strategy 50_Original.zip
  source: https://drive.google.com/file/d/1hgoVzpjTgwYbtuNtzrWd1zP0oj3zaM_D/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/Copy of Strategy 50i.zip
  source: https://drive.google.com/file/d/11Fr72VANCeU8kirrgevzFxuMal62hBqw/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/Copy of Strategy 50f1.zip
  source: https://drive.google.com/file/d/1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/Copy of Strategy 50g1.zip
  source: https://drive.google.com/file/d/1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/Copy of Strategy 50d.zip
  source: https://drive.google.com/file/d/1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-50c__1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/Copy of Strategy 50c.zip
  source: https://drive.google.com/file/d/1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/view?usp=share_link
- file: downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/Copy of Strategy 50a1.zip
  source: https://drive.google.com/file/d/1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/view?usp=share_link
---

# Automated Trading Strategy #50

*Strategy 50 is our first portfolio strategy. You can also trade each contract on its own. Within the portfolio, ES and YM have the highest profit factor at 8.61 and 11.57, respectively.*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-50) · 2022-07-07 · Strategy Descriptions · paid subscribers

*There is no guarantee that these strategies will have the same performance in the future. Some may perform worse and some may perform better. We use backtests to compare historical strategy performance. Backtests are based on historical data, not live data. There are no guarantees that this performance will continue in the future. **Trading futures is extremely risky. If you trade futures live, be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

One of my new favorite shows is called *Pirate Gold Of Adak Island* and it’s a reality tv series that documents a treasure hunt for approximately $365 million of gold buried around Adak Island in Alaska. Buried in 1882, a few tins of gold coins have been found in the 140 years since it was buried, and now this show seeks to document an attempt to find the rest. I won’t spoil the show for anyone that plans on watching it, but it did not disappoint.

In many ways, what we’re doing with this newsletter is the same thing they’re doing on Adak Island. We know there’s gold, but we have to find it. ATS seeks to document the journey.

As a quick reminder, our goal is to find the holy grail of automated trade strategy. Today we’re publishing a milestone strategy: **Strategy 50**. These are all the strategies we’ve published so far on our hunt.

![](images/1a75efa8-9be6-485d-a957-7c32324bc190_1718x704.png)

![](images/35768182-8b63-45e5-b9d7-28de28b5ceb9_1719x640.png)

*Click [here](../2021-08-06-strategy-descriptions/index.md) for links to all strategies.*

Where are we now? Like the treasure hunters in Adak Island, Alaska, we’ve found a few gold coins, but we’re looking for the treasure. And, we may have found that treasure in Strategy 50. It uses a minute based data series on **several different contracts** on the same **high performing**, **low trade count** strategy.

These are the futures contracts we backtested:

- 6B - British Pound (FX)
- 6E - Euro (FX)
- CL - Crude Oil
- ES - E-Mini S&P 500
- FDAX - DAX
- GC - Gold
- NQ - E-Mini NASDAQ 100
- RTY - E-Mini Russell 2000
- YM - Mini Dow
- ZB - 30 year Bond
- ZN - 10Year Note
- ZS - Soybeans
- ZW - Wheat

The **standard backtest,** based on Strategy 50 and a 10 minute data series yielded the following results:

![](images/2c40b8ae-1156-426d-a1f7-cc0f5600bf38_1439x803.png)

Both charts show the results of Strategy 50 over one year. The *top chart* shows the results of the strategy when it **closes at the end of the day**. The *bottom chart* shows the results of the strategy when it **does not close at the end of the day.** In general, strategies that close at the end of the day pose less risk, but are less profitable. You also don’t have to pay initial margin. As a result, we tend to focus on strategies that close at the end of the day, but I wanted to show the results of both scenarios. To learn more about the impact of initial margin, click [here](../../ats-research/2022-01-29-futures-margin-what-is-it-and-how/index.md).

In the top chart, you’ll notice that ES and YM have the highest profit factor at 8.61 and 11.57, respectively. The trend continues in the bottom chart with ES and YM having a profit factor of 9.14 and 13.22, respectively.

If we look at the number of profitable trades compared to unprofitable trades, ES and YM also lead the pack. In the first chart YM is profitable 87.88% of the time and ES is profitable 80% of the time. This is the same for both charts.

If we look at total portfolio results in green, we have an average profit factor of 2.43, and an annual net profit of $64K on 430 trades for Strategy 50 if it closes at the of the day. If it *does not* close at the end of the day, the average profit factor, net profit and trade count increases to 2.67, $73K and 434, respectively.

Due to the way in which portfolio stats are presented, we don’t have a max drawdown to share, but the average max drawdown for each contract is less than $1,500 under both scenarios.

What are the main takeaways here? There are several:

- If you can only trade one contract, or if you want to start with one contract on Strategy 50 use YM. YM only made 33 trades in the standard backtest, but 88% were profitable. Unfortunately, YM only made $8,875 in one year, which is low.
- One way to increase net income is to add additional YM contracts, so instead of running only 1 contract for $8,875, you can run 5 contracts for 5x the net income. Another way to increase income is to add additional contracts using the same strategy. For our portfolio we decided to run everything except for ZW, ZS, and ZB.

The first step in our testing process is to run a standard backtest. The next test is a backtest using high order fill, however, you can’t do this when you’re using more than one underlying contract so we had to skip to the next test: market replay. Market replay results are more accurate than both standard and high order fill results because there’s more data — more data equates to a better simulation of the market and how the strategy will perform in the market.

Unfortunately, due the size of data for market replay it is difficult and time consuming to run market replay data for a year so we just ran it for two weeks from 6/12/2022 to 7/1/2022. The results were mixed. Certain contracts like YM and ES confirmed the standard backtest results. Other contracts like FDAX, NQ and ZN did not. In fact, the results were the exact opposite. So we flipped the strategy on these contracts and ran them over the same time period. These were the results:

![](images/737eeb77-eacc-4900-9749-42f045bf34c3_520x235.png)

This is the portfolio we’ll be tracking in the Mudder Report going forward for Strategy 50.

Now it’s time for some bad new/good news.

**Bad news** - The bad news about Strategy 50 is that the market replay results varied from the standard backtest. The results varied so much that we had to manipulate the final portfolio results (flip the strategy for three contracts). I contemplated throwing this strategy out altogether. But there’s some good news here too.

**Good news** - First, YM and ES perform exceptionally well using Strategy 50 in both the standard backtest as well as the market replay. Second, both YM and ES also performed *much better* in terms of net income, which is the reason we’re using multiple contracts on Strategy 50 in the first place. If the market replay test is showing much higher net income for YM and ES, we can focus on only using YM and ES for the portfolio. **Combined, the two contracts have an average profit factor over 10 for Strategy 50**, which is phenomenal. Third, one of the primary benefits of a portfolio is that it spreads the risk around. This portfolio is diversified in both strategy command and contract type. By testing this portfolio strategy, we’ll have a chance to see what this diversification looks like over time.

Admittedly, Strategy 50 has the potential to be one of the best or worst strategies we’ve ever shared, but based on preliminary results I have good reason to think it’s the former. And with stats this good, that good reason is enough to really excite the soul.

The next step in the test is to run the portfolio strategy on a simulated live account on a virtual server located in Chicago (the closer you can get to the actual exchange, the better), which is what we’re doing now. We just started the live test on Tuesday (7/5). Over the next few months we’ll know what kind of strategy this is. It’s too soon to tell just yet, but subscribers can follow results of this portfolio in the Mudder Report.

The first report on Strategy 50’s live performance will come out in the next Mudder Report.

Now, I’m going to get into how to recreate Strategy 50. The strategy is also available for download (C#) below.

### Strategy Performance

We found Strategy 50 after much analysis around the same basic structure. We’ve looked at this divergence structure before in [Strategy 43](../2022-02-15-automated-trading-strategy-43-and/index.md), but this time we went back to see which parts of that strategy were the most successful. Ultimately it led us to 8 different strategies (and I’ve included all 8 strategies in the download section below). Originally referred to as Strategy 50c1, Strategy 50 is the best of those strategies.

Now, this is going to get a little confusing, but I’m hoping it helps to provide an understanding for how we found Strategy 50.

In Strategy 43, we introduced the idea of creating a double variable around two indicators. Strategy 43 is the cumulative product of all those variations. For Strategy 50 we wanted to find the best performing variations so we dissected Strategy 43 and performed a standard backtest on each possible variation. These are the results of all combinations with a profit factor of 2 or higher:

![](images/e7f609ac-5967-437f-ad77-7683e0ead539_1043x828.png)

*\* Strategy 50 is Strategy 50c1*

Note, we optimized each strategy based on minutes. You’ll notice that 54 combinations had a profit factor of 2.0 or above.

If you were to trade the entire portfolio, based on standard backtest results, net profit is $613K and profit factor is 3.66. However, we don’t like to trade multiple strategies on the same contract because it may produce conflicting long/short orders (even with the low trade count) — we only want to trade the best strategy on each contract. So, we put the strategies with the highest profit factor (top chart) and highest net income (bottom chart) for each contract into a separate portfolio. These were the results:

![](images/39ee1f6f-857d-420c-bd33-9e526d53463f_1041x426.png)

Strategy 50c1 is the highest performing strategy across most contracts. So we took Strategy 50c1 and renamed it Strategy 50.

I’m going to provide you with all 8 downloads for all 8 strategies above (Strategy 50, 50_original, 50d, 50i, 50f1, 50c, 50a1 and 50f) in the ‘downloads’ section below — again, they are all variations on Strategy 50. I’m also going to provide a description for how to create Strategy 50.

Now, let’s get into the strategy description. All downloads are available (C#) at the end.

<!-- paywall-break: everything below was behind the subscriber paywall -->

### Strategy 50 Description:

We found Strategy 50 as a continuation of our research on divergence theory. It builds on Strategy 43 and uses variables to represent prices and MACD values at a previous cross up and/or down. For an overview on creating variables, start with the Strategy 43 description. We also explain why we’re using MACD to find the slow moving trend.

These are the variables and actions we created for Strategy 50. Note that the underlying contract is the 60 minute RTY futures contract for all variables. This is the same for all strategies under Strategy 50.

### Variables

The first variable is the previouscrossupbid:

- **PreviousCrossupBid** = The bid price the last time the MACD crossed above the MACD average on the 60 minute RTY.

  ![](images/1fecfe46-d343-41fe-a004-2f496bfbe7bc_830x611.png)

The second variable is the previouscrossdownbid:

- **PreviousCrossdownBid** = The bid price the last time the MACD crossed below the MACD average on the 60 minute RTY.

  ![](images/7bfd48d6-0198-4b45-9fce-b3be436ba6d9_826x612.png)

The third variable is the previouscrossaboveMACD:

- **PreviousCrossaboveMACD** = The value of MACD the last time the MACD crossed above the MACD average on the 60 minute RTY.

  ![](images/53696052-54d5-4b52-9800-e3d3582049b6_819x607.png)

The fourth variable is the previouscrossdownMACD:

- **PreviousCrossdownMACD** = The value of MACD the last time the MACD crossed below the MACD average on the 60 minute RTY.

  ![](images/6e8829fb-79cd-4f55-bc65-51ec4273c6e6_826x611.png)

\
Then we can use these variables to create the following command structure for Strategy 50.

### Strategy 50 Command Structure

**Enter Long when:**

![](images/878a2575-a361-4a75-92aa-d5c491d6b761_826x608.png)

- Current bid for 60 minute RTY is greater than the **PreviousCrossdownBid variable**
- MACD for the 60 minute RTY crosses above MACD Avg for the 60 minute RTY
- Current MACD for the 60 minute RTY is less than **PreviousCrossdownMACD**
- **PreviousCrossaboveMACD < PreviousCrossdownMACD**

**Exit Long when:**

![](images/ab39e1e5-8466-4860-93b6-fec9cb1935f5_820x614.png)

- MACD for the **default data series** crosses above MACD Avg for the **default data series.**

***Additional parameters:***

- **Default Data Series: 10 minutes for all contracts**
- **IMPORTANT: You will need to update all expired RTY contracts to the current front month every three months (March, June, September, Dec)**

Ultimately, we ended up using Strategy 50 for 6 contracts in the portfolio and the reverse of Strategy 50 (‘Strategy 50 Reverse’) for the other 3 contracts, for a total of 9 contracts in the portfolio:

![](images/737eeb77-eacc-4900-9749-42f045bf34c3_520x235.png)

*Based on a market replay from 6/12/22 to 7/1/22*

This is the exact portfolio we’ll be tracking from week to week in the Mudder Report.

---

![](images/13c147cd-f6c4-428b-b3a1-bdab387f2043_900x675.jpg)

We like Strategy 50. We’re giving Strategy 50 a backtest score of 5, which is pretty high for a strategy with an average time in the market over 100, but since we’re unable to perform a high order fill backtest, we’re adding a buffer for caution. Again, we’ll be tracking this portfolio live in the Mudder Report so we’ll get some answers to these questions fairly soon.

What’s up next? Strategy 51 (coming out July 15) is a build up of Strategy 50 — we’re going to isolate YM and ES and add a risk management system that uses up to 5 contracts of each. Cash flows for this strategy are very interesting. Strategy 52 (Coming out August 1) is our first strategy based on Bollinger Bands. Preliminary tests are showing an annual profit factor of ~2.58. We’ve also got our July 2022 update coming out shortly. If you have any questions or feedback for us, let me know.

For links to all strategies click [here.](../2021-08-06-strategy-descriptions/index.md)

---

## **Download Strategy 50 for NinjaTrader 8 (C#):**

### [Strategy 50](../../../downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/Copy%20of%20Strategy%2050.zip "source: https://drive.google.com/file/d/11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/view?usp=share_link")

### [Strategy 50 reverse](../../../downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/Copy%20of%20Strategy50_Reversed.zip "source: https://drive.google.com/file/d/1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/view?usp=share_link")

### **[Strategy50_Original](../../../downloads/gdrive/copy-of-strategy-50-original__1hgoVzpjTgwYbtuNtzrWd1zP0oj3zaM_D/Copy%20of%20Strategy%2050_Original.zip "source: https://drive.google.com/file/d/1hgoVzpjTgwYbtuNtzrWd1zP0oj3zaM_D/view?usp=share_link")**

### [Strategy 50i](../../../downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/Copy%20of%20Strategy%2050i.zip "source: https://drive.google.com/file/d/11Fr72VANCeU8kirrgevzFxuMal62hBqw/view?usp=share_link")

### [Strategy 50f1](../../../downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/Copy%20of%20Strategy%2050f1.zip "source: https://drive.google.com/file/d/1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/view?usp=share_link")

### [Strategy 50g1](../../../downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/Copy%20of%20Strategy%2050g1.zip "source: https://drive.google.com/file/d/1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/view?usp=share_link")

### [Strategy 50d](../../../downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/Copy%20of%20Strategy%2050d.zip "source: https://drive.google.com/file/d/1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/view?usp=share_link")

### [Strategy 50c](../../../downloads/gdrive/copy-of-strategy-50c__1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/Copy%20of%20Strategy%2050c.zip "source: https://drive.google.com/file/d/1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/view?usp=share_link")

### [Strategy 50a1](../../../downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/Copy%20of%20Strategy%2050a1.zip "source: https://drive.google.com/file/d/1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/view?usp=share_link")

---

## Download Instructions

Ninjatrader download instructions are listed below.

1. *Click on the link above to download the file from Proton or G drive.*
2. *Download the Strategy to your desktop, keep them in the compressed .zip file.*
3. *From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On*
4. *Select the downloaded file from your desktop*

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm).

---

*Performance Chart Column Definitions:

- **Strategy** - The name of the strategy.
- **Trades** - The number of trades used in the backtest to analyze performance. Our goal is ~1,000 trades for comparison.
- **Start date**- The beginning date of the backtest.
- **End date** - The ending date of the backtest.
- **# of days** - The number of days in the strategy.
- **Drawdown** - This refers to the maximum drawdown statistic, which provides you with information regarding the biggest decrease (drawdown) in account size experienced by the strategy. Drawdown is often used as an indicator of risk.

  *Drawdown = single largest Drawdown*

  As an example, your account rises from $25,000 to $50,000. It then subsequently drops to $40,000 but rises again to $60,000. The drawdown in this case would be $10,000 or -20%. Take note that drawdown does not necessarily have to correspond with a loss in your original account principal.
- **Return on Max Drawdown** - We’ve added a dollar value for max drawdown along with a measure of return (return on max drawdown), which is calculated by dividing net profit by the max drawdown. In this way, max drawdown is considered the max capital investment. You can use the dollar value of max drawdown as a proxy for how much capital you need to trade the strategy. And, the higher the return on max drawdown, the better the strategy is in terms of risk/reward.
- **Percent Profitable** - This is a metric that shows the number of winning trades divided by the number total trades.
- **Profit** - The net profit made on the strategy for the backtest.
- **#trades per day** - The average number of trades made per day using the strategy.
- **Profit / Day** - The average profit made per day.
- **Profit / Trade** - The average profit made per trade.
- **Lowest daily new profit** - The worst performing day of the strategy in the backtest.
- **Highest daily net profit** - The best performing day of the strategy in the backtest.
- **Profit Factor** - Gross Profit divided by Gross Loss
- **Lowest daily cumulative new profit** - The worst performing day on a cumulative basis.
- **Highest daily cumulative net profit** - The best performing day on a cumulative basis.
- **Backtest Risk Score** - The backtest risk score is a score we give each strategy as an assessment of backtest risk. Backtest risk is a function of negative slippage. Slippage is any deviation from the backtest results. Ideally, we want a backtest score of 1, but certain factors like volatility, net income per trade and the amount of time the trade stays in the market can increase the score. Strategies with a high backtest score may need additional help to work in live simulated trading. For example, adding a limit order or increasing the frequency on the data series can help.
