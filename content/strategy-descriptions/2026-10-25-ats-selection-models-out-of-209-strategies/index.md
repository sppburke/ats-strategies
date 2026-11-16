---
title: 'ATS Selection Models: Out of 209 Strategies, Which Should You Run? '
subtitle: One Selection Model Won 84% of Its Picks and Never Had a Red Week
date: '2026-10-25'
updated: '2026-10-28'
url: https://automatedtradingstrategies.substack.com/p/ats-selection-models-out-of-209-strategies
slug: ats-selection-models-out-of-209-strategies
post_id: 219599149
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- Selection models
- Intermittant Portfolio
- Wave 4
- APMs
wordcount: 1134
comments: 0
reactions: 4
description: One Selection Model Won 84% of Its Picks and Never Had a Red Week
cover_image: images/518f1590-4f39-492e-bbf9-499bca340902_944x707.jpg
---

# ATS Selection Models: Out of 209 Strategies, Which Should You Run? 

*One Selection Model Won 84% of Its Picks and Never Had a Red Week*

> [Original post](https://automatedtradingstrategies.substack.com/p/ats-selection-models-out-of-209-strategies) · 2026-10-25 · Strategy Descriptions · paid subscribers

![](images/4b4b8aec-5502-4005-a1f9-7c10a45f4fac_1021x434.png)

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

> ***Housekeeping:***
>
> *Before we dig in, a quick favor: if you like what you read, give it a heart and subscribe. Those hearts show me what you're most curious about.*
>
> A note on the schedule: there’s no Wave 4 update this week. This look at selection models takes its place, and the Wave 4 update will be back next week.

Mankind has largely managed to extricate itself from the food chain. In trading, that option doesn’t exist. Once we enter a trade, we expose ourselves to a market we cannot control. Survival depends on choosing exposure carefully, and keeping the cost of being wrong manageable. Traders who last live for tomorrow.

What we’re doing here is building a tool set, like a quiver of arrows with different arrowheads and features. Indicators, automated trading strategies, APMs and selection models are all tools that can be used to level yourself up the food chain.

Today, I want to take a closer look at selection models.

The control a trader has comes before the trade: which strategies to run, how many, when. Edge often comes in patches, what I refer to as intermittent alpha. A strategy prints for three weeks, bleeds for two, then prints again. Margin is limited, so you can’t run everything. Selection models help to automate that decision.

Don’t confuse selection models with APMs (automated portfolio managers). Think of a Michelin-starred restaurant. The Front Page is the menu. The maître d’ tells you which few dishes to order from it. The chef cooks each order, deciding plate by plate what goes out and what gets sent back. A selection model is the maître d’: it manages which strategies run. An APM is the chef: it manages their trades. Both manage exposure.

Right now, the chef isn’t cooking from the maître d’s orders. The APMs work from all the strategies in the Wave 4 test. The ultimate goal is for the chef to cook only what **the best** maître d’ orders: APMs managing the picks of the best selection model.

#### The Front Page Is the Official “Selection”

The Front Page of [atsforwardtest.com](https://atsforwardtest.com) is the first selection model. Of the 209 strategies trading in the forward test, it shows ***only the ones that pass its gates on profit factor, net income and days enabled***.

![The Front Page of atsforwardtest.com: the total for every strategy on the page since July 26](images/3319c5e7-2350-4764-b6a0-6f886fb73c64_1100x1255.jpg)

*The Front Page of atsforwardtest.com: the official selection, and the one to beat.*

Look at the total at the top: $373,320 since July 26. That’s every strategy on the page today, counted over its whole record. Last week, it lost $27,056. The goal for every selection model is to beat the Front Page. Here is how the top seven models did last week, October 19 to 23:

![](images/f447a8f0-cfc2-4a3f-8672-782cc788c43e_1035x426.png)

Every model is scored on the same weeks, against the Front Page as it stood at each pick.

**The heat map is the main view.** One row per model, one column per week or day. Each cell is the dollars *that* model’s picks made that period, 0 if nothing traded, and the last column is the model’s net profit. Rows run from best to worst; you can see who makes money, who makes it steadily, and who’s carried by one big week.

**The table adds the detail.** Here are seven models from it, over the ten weeks ending August 21 through October 23. Three have been in the black for 10 out of 10 weeks.

![](images/720ccbb9-e56b-441d-a999-e4a10ce931c7_1097x877.png)

- **Never a red week.** **Eleven weekly models finished all ten weeks in the black**. V3.6, V2.8 and V3.8 are three of them. Their worst weeks were small gains.
- **Highest win rate.** V2.8 and V3.8 both won **84% of their picks**. A5 is close behind at 81%, with one red week.
- **Highest net profit.** A1, A2 and A3 made two to three times what any Front Page model made, and they don’t win picks any more often.

Most models pick from the Front Page, however, the “A models” pick from ***every strategy in the forward test that has traded at least 20 days, including strategies that aren’t on the Front Page***. The A group is the group I’m most interested in, because they specialize in buying laggards, but their profit is also concentrated.

#### How to Read a Model Page

Click any model for its page. Each one shows the same things:

- **Net profit** at the top right, and the model’s curve against **the Front Page, the dashed line**, over the same weeks.
- **Hit rate:** the share of single picks that finished up.
- **Weeks up:** the share of weeks the picks together finished up.
- **Income ÷ drawdown:** dollars earned for each dollar of the worst slide.
- **Max weekly drawdown, best week and worst week.** A positive worst week means even the worst week was green.

Here are a few examples:

![V3.8 model page on atsforwardtest.com: net $18,679, 84% hit rate, every week in the black, against the Front Page](images/ce1110a9-cf8e-4298-9a8c-180784d2c67b_944x677.jpg)

*V3.8.*

![A5 model page on atsforwardtest.com: net $51,876, 81% hit rate, nine weeks in ten in the black, against the Front Page](images/518f1590-4f39-492e-bbf9-499bca340902_944x707.jpg)

*A5.*

![A1 model page on atsforwardtest.com: net $164,024, 69% hit rate, nine weeks in ten in the black, against the Front Page](images/b622adc9-ccda-4126-a83b-a2593290a0da_944x687.jpg)

*A1.*

#### **This Week’s Picks**

![](images/f01d7831-b7fe-4f76-8a5c-0d1668f85e01_1124x260.png)

Each model’s page lists them under “This week’s picks,” with the date they were declared: V3.6, V2.8, V3.8, A1 and A5. Paid subscribers can see every model on the Selection Models tab of the members page at atsforwardtest.com.

Weekly picks are declared Friday at 4:30 p.m. Central, after the close, for the week ahead. The week is scored after Friday’s close. The result shows up on each model page under “Last week’s picks,” next to what the Front Page did the same week, and as a new column on the heat map.

#### This Week’s Picks: October 26 to 30

Out of 30 weekly models (I will be reducing over time), the seven below are the leaders on the three measures that matter most: ***weeks in the black, win rate and net profit.*** Among the eleven models that never had a red week, V3.6 made the most money and V2.8 had the highest win rate. V3.8 is here because it ties V2.8 on win rate. A5 has the next-highest win rate, and A1, A2 and A3 are the three highest earners. All figures cover the ten weeks ending August 21 through October 23.

<!-- paywall-break: everything below was behind the subscriber paywall -->

**V3.6: 6 strategies.**

![](images/bb7c998e-67b0-4651-869b-e2c5a97939ce_1329x567.png)

**V2.8: 3 strategies.**

![](images/78ac6241-aa29-4815-b7e9-2ce4dadb3915_1103x262.png)

**V3.8: 4 strategies.**

![](images/42e972a4-3d52-44cd-93af-eff7155dc872_1061x309.png)

#### Final Thoughts

Choosing exposure is the connection between selection models and automated portfolio managers. The former determines which strategies get an opportunity; the latter governs participation. In the food chain, both matter: where you hunt and how much danger you expose yourself to in pursuit of a meal.

Today, these are separate experiments. Meanwhile, the APMs haven’t delivered the performance I want. That raises a useful question: might they perform better when managing strategies chosen by better selection models? Rules governing risk, trading hours, entry permissions, or exits may produce different results depending on the strategies they manage.

Connecting those layers is planned for Q1 2027.

Subscribers can watch every model, winners and losers, on the members page / Selection Models Tab at [atsforwardtest.com](https://atsforwardtest.com), updated every hour. I look forward to hearing your thoughts/feedback.

*If you have any questions, comments or concerns, please contact me here: Celan at AutomatedTradingStrategies@protonmail.com.*
