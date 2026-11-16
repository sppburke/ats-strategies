---
title: 'Automated Trading Strategy #84: Dormancy Mechanisms'
subtitle: What can we learn from seed strategy?
date: '2024-06-29'
updated: '2024-06-30'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-84-dormancy
slug: automated-trading-strategy-84-dormancy
post_id: 146096688
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '84'
wordcount: 1655
comments: 0
reactions: 2
description: What can we learn from seed strategy?
cover_image: images/83a6b8c1-aa0c-44d8-a673-6d17586220c5_920x1155.png
downloads:
- file: downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER LICENSE AGREEMENT (EULA) .pdf
  source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing
- file: downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/Strategy84filter.zip
  source: https://drive.google.com/file/d/1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/view?usp=sharing
---

# Automated Trading Strategy #84: Dormancy Mechanisms

*What can we learn from seed strategy?*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-84-dormancy) · 2024-06-29 · Newsletter · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use risk capital to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future (good or bad)—that’s what makes the hunt for the holy grail so difficult. **This is why the best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

We’re on the hunt for the holy grail of automated trade strategy. We haven’t found it yet, but we get closer every day. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for links to all strategy descriptions and [here](../2022-05-26-frequently-asked-questions/index.md) for answers to some frequently asked questions.

> Animals are something invented by plants to move **seeds** around.
>
> Terence McKenna

### Automated *Seed* Strategies

Squirrels are fascinating creatures. If I ***did*** have a personal mascot, it would be the squirrel. My first pet was a flying squirrel. One of my dogs is named Squirrel. I sponsor several video feeds across the world to study squirrels. If, as the late Terrence McKenna postulated, animals were designed by plant-life to help with seed distribution, I have no doubt that the squirrel would be *their* holy grail. Studies suggest that ground squirrels fail to recover about 26-74% of the nuts they bury.

![](images/ef40e682-a5d7-49ae-941b-2d7a3c678ab9_1340x1324.png)

*Artic Ground Squirrel*

On March 6, 2012, Russian scientists published a [paper](https://www.pnas.org/doi/pdf/10.1073/pnas.1118386109) that shocked the world. They announced the discovery of a *stash* of seeds buried in the permafrost of northeastern Siberia. According to the paper, the seeds were buried some 31,800 ±300 years ago by Arctic ground squirrels in ancient, fossilized burrows buried 38 meters below the surface. The fruit found was undisturbed and had never been thawed from a temperature of −7 °C—they were preserved in pristine condition. Amazingly, scientists were able to extract some of the seeds from the fruit. The plant that emerged was identified as **Silene stenophylla**, a flowering plant native to Siberia.

![](images/83a6b8c1-aa0c-44d8-a673-6d17586220c5_920x1155.png)

Some plants have seeds that sail with the wind. Other plants have developed ways to use time as a measure of distance. The latter developed seed coats and dormancy mechanisms to protect the genetic material of each seed from environmental factors—these seeds developed an evolutionary edge over those that had no protective coating.

There are many different types of seed dormancy mechanisms: Cyclamen seeds exhibit morphophysiological dormancy, where both embryo and physiological factors play a role. Serotinous plants have cones or fruits that remain closed and protect the seeds until they are exposed to the intense heat of a fire ensuring that seeds are released onto nutrient-rich ash soil. It also eliminates competition in the process — the Jack Pine, Lodgepole Pine and Banksia shrub have serotinous cones that open and release seeds when exposed to wildfire. Many fruit seeds, such as those of berries, cherries, and tomatoes, can only germinate after being eaten and excreted by animals. In this way the animal acts as both taxi and fertilizing agent.

The diversity of dormancy mechanisms across different plant species highlights the brilliant and enduring strategies plants have employed across millenniums to survive and thrive in diverse ecological niches. Perhaps we can use nature as a guide to help develop our own dormancy mechanisms to improve the robustness of automated trading strategies in diverse *market* regimes.

### Can Seed Dormancy Mechanisms Help Us Find The Holy Grail

> Sometimes big trees grow out of acorns - I think I heard that from a squirrel.
>
> Jerry Coleman

There are some interesting similarities between the concepts of seed dormancy and creating a profitable automated trading strategy. Both processes involve improving the viability of an automated program (one is biological and the other artificial).

If there’s anything I’ve learned from the live test and the forward test, it’s that most strategies do well under the right market conditions. The conundrum is identifying those conditions. Likewise, the seeds of the Silene stenophylla had no way to predict the future, but they *could* use a dormancy trigger to enable the seed’s program when optimal environmental conditions emerged. If time is on your side, an intrinsic attribute of automated systems, the seed does not need to adapt itself to all market conditions, only the best one.

Strategy 84 is a simple strategy, but it has a filter that can be applied to all automated strategies. I’ve been playing around with it myself over the last three months and I think it’s a real game changer in the hunt.

How much of a game changer?

I was able to take the most basic strategy and make it highly profitable. For example, here’s an example of a simple strategy that anyone could make:

- Enter Long when MACD crosses above the MACD average
- Exit Long when MACD crosses below the MACD average

These are the backtest performance results from this strategy if run over **the last two months:**

![](images/0b431ee1-1df9-4ef5-8dbe-76d45e0ba5d7_2873x522.png)

The strategy is profitable, but not as much as I like to see in backtests. It also requires large drawdowns. On average it made ~60 trades or 1.5 trades per day, and has an average percent profitability of less than 50%. What happens if we add a dormancy mechanism?

![](images/f4531559-a2c6-42a0-b386-b4ae711125d7_3107x581.png)

This is the same strategy, but it uses a dormancy mechanism to help focus on the most profitable trade opportunities. Average profit factor is up considerably from a median average of 1.86 to 8.48. The average percentage of profitable trades has increased significantly as well. Perhaps the most dramatic difference from a risk management perspective is the considerable decline in drawdown.

Low trade count ***is*** an issue, but you can use this dormancy mechanism across instruments. These are the results after running the same strategy and filter across a basket of futures instruments over the last two months:

![](images/6383f9fc-4c41-41dd-9274-89b7f4c5ccec_2981x645.png)

Again, I’m not changing the strategy. The strategy itself is still very simple, but the filter allows us to focus attention on the most profitable trade opportunities.

I truly believe this filter is a game changer for the hunt. I hope you enjoy using it as much as I do.

Now, let’s get into how to create this filter for your own ***seeds***.

<!-- paywall-break: everything below was behind the subscriber paywall -->

### Strategy 84 Description, Command Structure & Download (C#)

As you may have guessed by now, the filter applied is based on time, not price. In particular, four different time periods throughout the day. It also gives you the ability ***optimize on each time period*** to find the most profitable period.

By using time, we are able to run strategies based on the most optimal times of day. Since the volume in each market is largely driven by time of day, we can use time of day as a proxy for managing both volume and volatility.

The filter also gives you the ability to optimize on each time period and the True/False output in the Parameter settings tells you whether or not you want to trade during these time frames or not. “True” means you want to trade that time period; “False” means you want to disable during that time period to get the best results.

Here’s a screenshot of the strategy with Parameters. I’ve expanded the results for NQ to show Parameter settings as well. The first number in the Parameter settings is the Data Series in **minutes**.

![](images/83c1868d-2467-4d73-b62b-3e48620af079_3096x1035.png)

The applications here are many. It’s up to you to select the time period, and this is something I’ve been having a lot of fun with as well. From a diversification and capital allocation perspective, this also gives us another way to think about diversifying the portfolio and avoiding the fear of being overexposed during certain times of day. It also gives us another way, in addition to the strength of the signal and cumulative net income, to attach a dynamic/smart logic behind scaling up.

These are the settings used to run the optimization above:

![](images/12c9478d-bb7c-4574-a1a4-0cd6042867c2_645x2151.png)

And these are the screenshots that go along with the strategy in NT8s Strategy Builder:

![](images/ed993cd1-f205-44e7-93c2-8f79579696aa_1852x1801.png)

![](images/c8390e89-8586-4ca5-b26b-295f4be1add4_1858x1800.png)

![](images/e4f249ba-580f-4836-ae17-d0b9700f57ed_1853x1800.png)

![](images/a68da3da-d4df-4b11-bc2f-9957656eea3b_1849x1802.png)

![](images/d0281b83-f0e8-422b-83fe-a189b5f654a8_1853x1803.png)

*NT8 Strategy Builder Tabs*

This isn’t just about only running the strategy during certain time periods, it’s about turning those time periods into a variable that we can optimize on.

You can use the “time of day” filter in the Analysis view of the Strategy Analyzer to help identify the best time periods for the strategy. You can then pin down entry based on a few minutes or a few hours. It also allows you to take out certain highly volatile time periods.

Future research includes:

- Testing on HWR strategies
- Using shorter /different time periods; perhaps even hourly
- Assigning greater capital to the best performing time periods

Again, you can use this filter on any strategy. You can also add more time periods to the filter and or change the time associated with each filter. Keep in mind that you have to have enough trade opportunities in the strategy for this to work.

Good luck and as always, let me know if you have any questions/comments/suggestions.

The hunt continues…

Contact: AutomatedTradingStrategies@protonmail.com

---

### Download Strategy 84 for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the [end user agreement](../../../downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER%20LICENSE%20AGREEMENT%20%28EULA%29%20.pdf "source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing").

### Click [here](../../../downloads/gdrive/strategy84filter__1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/Strategy84filter.zip "source: https://drive.google.com/file/d/1IHDEPFXM-oDhu8YMBkeIcJz97VtfTPjf/view?usp=sharing") to download strategy 84

Download the Strategy to your desktop, keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On

Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
