---
title: How To Update A Strategy To The Current Front Month In NT8 Using The Strategy Builder
subtitle: '...and a slight change to our rollover strategy for triple witching in December.'
date: '2022-11-29'
updated: '2023-12-30'
url: https://automatedtradingstrategies.substack.com/p/how-to-update-a-strategy-to-the-current
slug: how-to-update-a-strategy-to-the-current
post_id: 86454023
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1115
comments: 0
reactions: 0
description: '...and a slight change to our rollover strategy for triple witching in December.'
cover_image: images/5c8b6a91-7dae-4aff-878f-7150ee27917a_1588x614.png
---

# How To Update A Strategy To The Current Front Month In NT8 Using The Strategy Builder

*...and a slight change to our rollover strategy for triple witching in December.*

> [Original post](https://automatedtradingstrategies.substack.com/p/how-to-update-a-strategy-to-the-current) · 2022-11-29 · Newsletter · paid subscribers

*Update: 12/30/23—Quick update for those of you that are comfortable working with code. When I first wrote this I only used the Strategy Builder to create strategies, so the tutorial below is for those of you that prefer to use the Strategy Builder to make updates. If you’re comfortable with code there’s a much faster way to update embedded contracts:*

- *Pull up the strategy in the Strategy Builder*
- *Unlock the strategy. You won’t be able to open the strategy for edit within the Strategy Builder after unlocking it, but you can always redownload from the [strategy list](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md).*
- *Do a quick find and replace (ie, find 12-23 and replace with 03-24),*
- *Recompile.*

*That’s it. Please let me know if you have any questions.*

---

---

If you follow us, you know that we primarily only trade futures. In a nutshell, it’s because futures provide exceptional leverage and price action, no borrowing is necessary to short, the market is highly regulated, and unlike stocks, the wash rule does not apply. But, it’s not all gravy.

*Before going any further it is important to say that trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account**. We recommend **using our strategies in simulated trading** until you/we find the holy grail of automated trade strategy.*

Futures contracts aren’t like stocks — they don’t exist forever or trade with the expectation to exist in perpetuity. Instead, futures contracts are “settled” at the end of the contract period. The length of the contract depends on the instrument, but it’s usually one or three months. When this happens, you have to close out positions in the old contract and open new positions in the new contract. Naturally, there’s a strategy involved here, and I’ll talk a bit more about what our rollover strategy is and how it’s changed to take advantage of the December rate announcement at the end, but first I want to give a quick tutorial on how to manually rollover the contracts/instruments embedded within our strategies.

For links to all strategies, click [here.](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)

### Why do you need to do this?

NT8 provides an excellent [tutorial on rollover options](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?rolling_over_a_futures_contrac.htm) within the platform. There’s just one problem, it doesn’t apply to strategies.

![](images/5c8b6a91-7dae-4aff-878f-7150ee27917a_1588x614.png)

In this case, you will need to update those strategies with more than one data series yourself. **This only pertains to strategies that use a second or third contract or instrument.**

### How can you tell if a strategy has an embedded instrument?

1. You can look at the ATS Strategy Description. If it uses more than one contract or instrument, there *must be* an embedded instrument.
2. You can also pull up the strategy from the Strategy Builder. If the strategy has a data series in the **Additional Data** tab, it is probably using more than one instrument. If there’s nothing there, the strategy only uses one data series.

   ![](images/9fe65d76-7a17-44aa-9e81-c381148e3875_826x710.png)

If there *is* something there, these are the steps you need to take to update the data series to the current front month.

### How To Manually Update The Additional Data Series Using The NT8 Strategy Builder

For this example, we’re going to use [Strategy 44](../../strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md). This is what the **Additional Data** tab looked like when we pulled up Strategy 44.

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/ace49c5f-4cbf-4260-9ae2-32955b6b9706_825x674.png)

We need to update it to the current front month, which is the December 2022 contract expiration.

The first step is to add the current front month. Click on Add and follow the prompts to add the most current month. Again, for this example, we want NQ 12-22 for the Minute Data Series *and* the Range Data Series.

![](images/57d54460-c5c3-4c46-a24c-53f3ca34c289_825x659.png)

***Note: We no longer use range as a data series because it results in large discrepancies between the backtest and real-time results.***

Now, we want to go through each tab in the Conditions and Actions section to update the data series to the most current front month. If you click on edit for the condition, you will see two input series:

![](images/92e25834-0af3-4084-bcb6-38f76b02fbc6_927x679.png)

We need to update these with the data series you just added for the December (or most recent) contract.

![](images/97f75254-ebec-49a2-83ba-ef2088b6401e_924x676.png)

You need to do the same to the bottom if it uses an additional data series.

![](images/e3ed3c19-336f-43b9-bc6c-109bbf270476_928x669.png)

For this example, you’re actually updating a variable we created. So the **Actions** screen looks like this when you pull it up. You want to click on **Set** to pull up the window.

![](images/3a1adec8-fa84-4a6f-a0dc-4e586a760dd7_931x675.png)

Then you want to update to the most current front month.

![](images/ef6e9e28-f266-4ff4-80b7-de7119d03442_927x672.png)

Do this for each tab.

When you’re finished, you can go back and remove any of the additional data series that you aren’t using. You’ll know that you’ve updated all instruments if you can remove the old instrument. That is, **you can only remove the old instrument if it is no longer in use.**

![](images/c5d97448-7778-4e5f-83e2-67876f40df00_925x674.png)

That’s it.

Not all strategies are this difficult. Some strategies are much easier to update. Some don’t need any update at all.

Now, I’m going to talk a bit about our rollover strategy, which was first introduced in the post:

> **[How To Set Up & Manage Automated Trading Strategies On A Virtual Server With NT8](../2022-10-26-how-to-set-up-and-manage-ats-strategies/index.md)** — Automated Trading Strategies, 2022-10-26
>
> One thing that differentiates our hunt from the others is that we’re testing many of our strategies using live data. The account is simulated, but the data is live. We’ve set this up on a virtual server and we’re currently in our sixth week of tracking the weekly performance of some of our best strategies and portfolios. You can read more about our real…

### Rollover Strategy Update

In my regular trading, I roll with contract volume. That is, the contract with the highest volume is the one I’m trading. Ninjatrader has an automated rollover system, but it connects rollover to a particular day rather than volume. This is generally fine, but it can cause problems when more than one contract is expiring, which is often the case during triple witching.

Triple witching is when equity options, index options and futures expire. The image below is a calendar from the NASDAQ trade calendar. Triple witching dates are marked with a blue circle. The next triple witching date is the 16th of December.

![](images/35eaa77f-732f-45af-958c-5a867635cd45_1042x393.png)

Our current rollover strategy is to exit all strategies two weeks prior to triple witching. In other words, we would stop running all strategies at the end of the trade session on December 2 and restart on the 20th as a way to avoid complications that tend to arise during this time period due to rollover. But, that would cause us to miss the FOMC Meeting announcement on Dec 14. So, we’ll close all strategies by the end of the trading session on Dec 15th and then re-enable on Jan. 2. The period between December 2 and December 15th will require greater management (read: more time) than normal to include: daily log outs to trigger automatic roll-over and greater scrutiny throughout the week to manage any issues that arise. I think it’ll be worth it for the price action we’re going to see on the 14th.

I’ll talk more about this in the next Mudder Report.

If you have any questions, let me know.

Celan

Contact: AutomatedTradingStrategies@protonmail.com.
