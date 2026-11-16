---
title: The First 100 Days of the ATS Forward Test
subtitle: 100 Days, 71,500 closed trades from 216 futures strategies, No Backtests
date: '2026-11-05'
updated: '2026-11-07'
url: https://automatedtradingstrategies.substack.com/p/the-first-100-days-of-the-ats-forward
slug: the-first-100-days-of-the-ats-forward
post_id: 223185188
type: newsletter
section: Newsletter
audience: only_subscribers
entitlement: full
tags:
- atsforwardtest.com
wordcount: 1452
comments: 0
reactions: 5
description: 100 Days, 71,500 closed trades from 216 futures strategies, No Backtests
cover_image: images/028cd9fd-3b79-4619-bbb5-4a1dc23dfd07_3752x1084.png
---

# The First 100 Days of the ATS Forward Test

*100 Days, 71,500 closed trades from 216 futures strategies, No Backtests*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-first-100-days-of-the-ats-forward) · 2026-11-05 · Newsletter · subscribers (free or paid)

![](images/4d9b9bf0-28d1-44f0-892d-51d9d0452b54_1323x561.png)

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

**Housekeeping***:*

*The Christmas Package goes out this year on December 25. That includes full source code for a handpicked set of strategies from the front page of atsforwardtest.com. **The package goes to paid subscribers as of November 9.***

---

On July 26th I started recording every trade from a forward test of automated NinjaTrader strategies on live market data. Each trade went on the record the moment it closed, and the record has been republished on **atsforwardtest.com** every hour since. This week the first of those strategies reached day 100 and I thought I’d commemorate the milestone with what we’ve learned.

First, let me answer the question I still get all the time: where are the backtests?

#### Backtests: The Challenge

At least five times a week, I get an email from someone who wants me to promote their backtesting application. I get it, because I used to be obsessed with backtests as well, but I’ve learned the hard way that they are horrible at predicting P&L.

For years (as documented here) I did **nothing but** run backtests, hunting for the perfect strategy. When I finally had it (Strategy 10), I ran it live, and it failed. I was gutted—publicly impaled by my own unicorn. The challenge is that backtest fails are *layered* so it’s hard to isolate the cause.

Let’s start with the **backtest engine**. Most simulators see four prices per bar (OHLC), so when a stop and a target sit inside the same bar, it has to guess which one filled first. Exotic bar types make it worse.

What about **historical data**? Trader forums are full of issues found in historical data. From whole weeks missing to a single bad tick spike. Timestamp issues exacerbate the problem and let’s not even talk about contract expiration. Futures roll every quarter, so years of NQ have to be stitched together. Back-adjust them and every older price shifts to close the roll gap. Leave them *unmerged* and the strategy sees a jump at every roll that was never a market move.

Okay, now let’s say you’ve figured out the fixes for the backtest engine and historical data. What about the research, which extends past the simulation, historical data and contract expiration issues.

Quantopian’s researchers compared 888 algorithms built on their platform against at least six months of out-of-sample results. The backtest explained almost none of what followed (R² below 0.025), and the more a strategy had been backtested, the **wider** the gap.

A [paper posted to arXiv](https://arxiv.org/abs/2609.34510) this September tested this head on. Fifteen researchers ran trading methods three ways: a backtest on historical data, paper trading on a live exchange, then real money. Of the 14 methods that made it to paper trading, the backtest had eight making money and six losing it. On paper, the backtest was wrong in both directions. Six of the eight winners lost money. All six losers made money. The backtest didn’t just overstate the winners. It picked the wrong ones.

A forward test takes all of this noise off the table and allows you to start the real analysis. In the forward test I’m sharing with you on atsforwardtest.com, each strategy is trading in real time, on live data. In 100 days that record has grown to about 71,500 closed trades from 216 futures strategies. The strategies that performed well are on the **Front Page**.

#### The Front Page at Day 100

![](images/028cd9fd-3b79-4619-bbb5-4a1dc23dfd07_3752x1084.png)

*atsforwardtest.com*

The Front Page lists every strategy with a profit factor of 1.25 or better and this week a small group of eight reached 100 days. These eight have traded for at least 100 days, as of November 3rd:

![](images/129acaf6-bfb2-4328-a9c2-1c94575bb306_982x519.png)

- Profit factor is gross profit divided by gross loss, so anything above 1 has made more than it gave back.
- Days Enabled counts every calendar day a strategy has been switched on.
- Days Traded counts the days it actually took a trade, which tells you how much market it has seen and the degree to which you can trust the track record.

Both [Strategy 3 D](../../strategy-descriptions/2021-01-14-automated-trading-strategy-3/index.md) and [115B](../../ats-research/2026-05-16-wave-3-takes-the-seat-twelve-strategies/index.md) have traded 69 of the 100 days enabled. Strategy 188 has made the most money, $307,075 over 43 days traded out of 100 enabled. [Strategy 47 A](../../strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md) has made 34 trades in 23 days traded, out of 100 enabled, *without a single loss.*

Some cards on the Front Page carry an **Array** pill. Those strategies don’t decide their own entries. They take their orders from the ‘array’, a shared signal built from the records of every strategy in the forward test and refreshed hourly. Nine of them are on the Front Page as of today. I look forward to sharing this strategy form with you in the coming months.

Other cards carry a **Pyramids** pill. Those strategies can add to a winning position instead of holding one entry at a time. Each add is the same size as the first, up to a cap set from the strategy’s own history, so it never holds a bigger position than it has actually reached before.

Strategy 188, the top earner on the page, is one of them, trading between 1 and 11 NQ contracts, typically 1. Strategy 247 does both. It takes its entries from the array and pyramids up to 5 MNQ contracts, typically 1, and it has made $7,388 with a 2.20 profit factor over 29 days traded out of 45 enabled.

![Strategy 247 card on the Front Page, showing the Pyramids and Array pills](images/940e6033-17ad-4dfe-a705-70b39295d24c_728x664.png "Strategy 247 card on the Front Page, showing the Pyramids and Array pills")

Neither 188 or 247 have been published here yet, but they are in the pipeline for future releases. To see which strategies have already been published, click on the button below. Some require a license, others are open code.

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

What else have we learned about the behavior of this $1M portfolio over the last 100 days?

- Most of these trades are quick. The median Front Page trade lasts 35 minutes, and a fifth are held longer than four hours.
- The best trade ran long. On October 14th, Strategy 188 held three NQ contracts for about nine hours and closed $33,090 ahead.
- Strategies [159](../../strategy-descriptions/2026-09-16-automated-trading-strategy-159-the/index.md) and [47 A](../../strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md) have each run for more than six weeks without a losing week.
- The best day belongs to Strategy 195: it made $86,170 on October 30th.
- Win rate is the least useful number on the page. [Strategy 48](../../strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md) wins just 26% of the time and still carries a 5.44 profit factor, because its average win is about 14x its average loss. Nine Front Page strategies win under 40% of the time and are profitable.
- Trades opened in the 2 a.m. (CST) hour averaged $525 across 195 trades, the best of any entry hour with at least 100 trades.

#### Beyond the Front Page

Click any strategy on the Front Page for its own page: days running, average win and loss, profitable days and its last 15 trading days.

Behind it sits ATS Research Lab, included with your ATS Substack subscription. It includes the rest of the forward test, with nothing held back:

- **Full Forward Test:** every strategy running, not only the ones on the Front Page. That includes the ones that lost money, and by how much, with the complete history back to the first day. This is where you’ll find the strategies picked by selection models that choose from every strategy, not just the Front Page. It’s also home to the strategies that swing around a profit factor of 1. They aren’t the kind you would run every week, but they’ve made some good picks for the selection models.
- **Selection Framework:** which instruments suit today’s conditions, the best hour and day to run each style of strategy, what has paid after this kind of session, and which strategies just turned or recovered.
- **Market State:** whether the market is a rubber band or a runaway train, which kind of edge is paying and which has turned, and where and when edge lives by instrument and hour.
- **Selection Models:** 29 models, 27 weekly and 2 daily, built from fixed rules and learners, that pick which strategies to run. Read more about Selection Models [here](../../strategy-descriptions/2026-10-25-ats-selection-models-out-of-209-strategies/index.md).
- **Edge Stability:** which parts of a strategy’s record persist and which don’t, and where in the holding period the money is made and lost.
- **Institutional:** what eight quant funds bought, sold and hedged last quarter, what speculators are holding, and whether those funds are converging on the same portfolio.
- **Calendar & Research:** the week’s high-impact releases, and a weekly radar of new trading research.

Everything updates hourly from the same record the Front Page is drawn from.

#### Next Stop: Day 200

The forward test keeps running and the Front Page keeps updating every hour. Day 200 lands in mid-February, and the record will be there for anyone who wants to check it against today.

Trade well!
