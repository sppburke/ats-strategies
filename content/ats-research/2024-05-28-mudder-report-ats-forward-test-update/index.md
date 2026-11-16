---
title: 'Which Strategy Is The Best? '
subtitle: ATS Forward Test Update
date: '2024-05-28'
updated: '2024-05-28'
url: https://automatedtradingstrategies.substack.com/p/mudder-report-ats-forward-test-update
slug: mudder-report-ats-forward-test-update
post_id: 144971434
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1488
comments: 0
reactions: 2
description: ATS Forward Test Update
cover_image: images/photo-1498612753354-772a30629934-df9dc13bda.jpg
downloads:
- file: downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/24_Subscribers.xlsx
  source: https://docs.google.com/spreadsheets/d/1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/edit?usp=sharing
- file: downloads/gsheet/2024__1o8ObqNwP_T3IbeuP-i75OmCHsdtsguaV_-0HWKQfl84/2024.xlsx
  source: https://docs.google.com/spreadsheets/d/1o8ObqNwP_T3IbeuP-i75OmCHsdtsguaV_-0HWKQfl84/edit?usp=sharing
---

# Which Strategy Is The Best? 

*ATS Forward Test Update*

> [Original post](https://automatedtradingstrategies.substack.com/p/mudder-report-ats-forward-test-update) · 2024-05-28 · ATS Research · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

**[Click here to read FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md)**

---

![red plant leaves](images/photo-1498612753354-772a30629934-df9dc13bda.jpg)

*Photo by Erol Ahmed on [Unsplash](https://unsplash.com)*

By far the most common question I get is:

> Which automated trading strategy is the best?

The question used to irritate me because it seemed lazy and this pursuit is not for lazy people. It requires a kind of obsessive diligence that you either have or don’t have for a thing. And, as much as I like to grow my portfolio with subscription revenue, I have no interest in helping anyone lose money—karma is a nasty business. That said, it’s a valid question. It’s the kind of question I might ask someone with a newsletter called Automated Trading Strategies, especially if I’d just purchased a subscription.

I also know that many of you have other things that require your time and attention (read: family, jobs, the general demands of life), and while you *would* spend more time on this if you *could*, it’s hard to carve out that time. So, while I still advise creating your own forward test to answer this question, I also want to do what I can to shorten your learning curve. That is the goal of this post.

**The ATS Forward Test**

ATS started with a simple nine strategy backtest published in January of 2021. Those initial backtests led to the development of better strategies, but copious backtests get you nowhere. So in January of 2023, the best performing strategies in the backtest were used to create the ATS Forward Test.

The ATS Forward Test is based on *live* data rather than *historical* data. Yes, the forward test takes longer to run because it’s in real-time, but the results are **more reliable**. That does not mean that the forward test is indicative of future results, only that it is a better model of how a strategy performs over a given test period because you aren’t relying on a simulation to accurately portray market data. This becomes particularly problematic when creating bar formations. The more complex the calculation, the more opportunities for error—good luck getting accurate backtest results with Renko bars.

Another issue is the frequency of bar formation. In general, the greater the frequency, the more calculation is involved in the simulation, which increases backtest error. Volatile instruments amplify this effect.

The best way to avoid these issues is to only use minute (or day) data on a time series of 60 minutes or higher. Keep it simple. That said, I am of the belief that more anomalies exist at higher frequencies (1, 2, 3 minute) as opposed to lower frequencies (45 min, 60 min, 270 min). I also believe that over the next 5 years, as the “rendering” of a market gets easier for the simulation to handle, it will create an opportunity to refine the hunt. I don’t know if any of you have tried the most recent version of ChatGPT, but it’s pretty remarkable. If advances in simulation technology follow suit, the next five years will be very interesting.

There’s also evidence to suggest that high frequency anomalies exist with intraday momentum or breakout strategies. I’m working with a few people on this strategy now. In particular, I’m trying to use [this](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4824172) article (thank you Klemen) as a foundation to create a momentum strategy based on high frequency, intraday trades.

To that end, and before I get into some of the findings from the forward test, I want to make a quick detour to request help from those of you with the time or inclination. If you’re interested in helping to develop this strategy let me know what you think of [this](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4824172) article. What are the main takeaways and what kind of strategy does it inspire you to create? Send an email or direct message to: *AutomatedTradingStrategies@protonmail.com*

I promise to respond to all submissions. Please be brief. I’m looking for people that can add value to a question. To be clear, the question is: **how do we create the most profitable intraday momentum strategy based on the lessons learned/best practices presented in [this](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4824172) article?**

Now, let’s get into the results and lessons learned from the forward test.

The forward test I’m about to share with you was created from the Q1 and Q2 2024 Backtest. It shows forward test results by both instrument and contract. It also shows the quantity of trades, profit and profit per trade.

Getting back to the original question: ‘Which automated trading strategy is the best?’, I look for strategies with the highest profit per trade, at least five trades per contract and a confirmation of some kind. An example of a confirmation is a strategy that is profitable on more than one instrument or a strategy that is profitable on consecutive contracts (i.e., 3-24, 6-24). I’ll give some examples of what I mean in a moment.

With that said, here’s a link to ATS forward test results from 1/1/23 to 5/24/24:

<!-- paywall-break: everything below was behind the subscriber paywall -->

[ATS Forward Test](../../../downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/24_Subscribers.xlsx "source: https://docs.google.com/spreadsheets/d/1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/edit?usp=sharing")

How am I using this spreadsheet? Since it contains all forward test data (the first strategy was started on Jan 1 of 2023), it is a good way to look at the performance of all strategies, on all instruments. In particular, you want to look at the **profit per trade** since not all strategies are run on the same number of contracts. Also, keep in mind that the parameters and frequency of bar formation change from quarter to quarter so you may need to go to the quarterly performance report from that quarter to know how to run the strategy. Please let me know if you need help with this.

I’ll be using this list to clean up the forward test for the second half of the year. It takes time, but if you work your way down the list you’ll start to see some low hanging fruit. I am working on a better way to visualize this data in chart form.

What else am I looking for?

I’m particularly interested in strategies that perform well on **non-NQ** **contracts** for the Live Test. Administratively, running all strategies on NQ is problematic. So, I’m looking at strategy performance from [April 1, 2024](../../../downloads/gsheet/2024__1o8ObqNwP_T3IbeuP-i75OmCHsdtsguaV_-0HWKQfl84/2024.xlsx "source: https://docs.google.com/spreadsheets/d/1o8ObqNwP_T3IbeuP-i75OmCHsdtsguaV_-0HWKQfl84/edit?usp=sharing") for **all** instruments.

On the whole:

- Strategy performance is way down on NQ compared to the first quarter.
- Only strategies 44, AI21, 16, AI6, AI3, AI13, 44b, AI18, 4, 32, AI1, AI12, AI19 have done well on the 6/24 NQ contract.
- Metals have been highly volatile lately, so no surprise SI is the best performing instrument followed by MNQ and YM.

  - SI did well with strategies: 32 and 71, but not so well with 4.
  - MNQ also did well with strategies: AI3, 71, AI14, and AI10.
  - YM is doing well with 83c.
- ZW and ZB performed well with strategy 80.
- I may also look at running:

  - ES on 32, 71, and 15;
  - RTY on 83c and 71; and
  - NG on 71.
- The belle of the ball is 71, which, except for NQ, QO and HG, performed well on MBT, MES, NG, RTY, ES, MNQ, and SI.

The question is: will this performance continue or change for the rest of 2024? That’s impossible to know, but I do know that some strategies performed well for both the 3-24 and 6-24 contract (equities). For NQ those strategies are: 32, 4, 44, 44b, AI12, AI13, AI14, AI2, AI3, AI6, AI8.

### Next Steps

I hope to have a Live Test update for you by the end of the week.

I also have an update coming for Strategy 4 shortly.

I’m also looking forward to testing out a theory I have about a change in [matching algorithms](https://www.cmegroup.com/education/matching-algorithm-overview.html) that occurs at the CME during holidays. I have no way of proving this, but I believe the exchange *changes* its matching algorithms from one that prioritizes price to one that prioritizes volume.

Instead of a focus on efficiency, which is a matching order system based on price and time, volume-weighted matching algorithms or volume-based matching algorithms give priority to larger orders. These algos are meant to incentivize larger traders or market makers to both provide ***and** **take*** liquidity. From a charting perspective, these markets are characterized by rapid price movements that result in false signals and/or extreme slippage. Again, this is only theory, but I’ll have an opportunity to test it out this week.

Please let me know if you have any questions/feedback/suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com
