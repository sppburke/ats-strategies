---
title: FAQ - ATS Forward Test
url: https://atsforwardtest.com/faq
kind: forwardtest-page
section: Forward test
source: atsforwardtest.com (simulated forward test on live market data)
fetched_at: '2026-11-17T01:40:58Z'
---

> Saved from [atsforwardtest.com/faq](https://atsforwardtest.com/faq) on 2026-11-17. Simulated results on live market data, before commissions and slippage, as the site states.

[← Back to the forward test](index.md)

# Frequently Asked Questions

New here? [Start Here](start.md)

Automated Trading Strategies · atsforwardtest.com

## About the Forward Test

Who builds these strategies?

**These are the research notes of a trader. For educational purposes only and not meant to be investment advice.**

Every strategy in this book was developed by Celan Bryant and published on [Automated Trading Strategies](https://automatedtradingstrategies.substack.com), who also owns and runs this website. This website is an extension of that work. Many strategies in the forward test have never appeared on Substack. To follow the writing, [subscribe free on Substack](https://automatedtradingstrategies.substack.com). To reach Celan directly, email [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com) or send a DM on Substack.

How can a model win only some of its picks and still be up every week?

A **pick** is one strategy for one week. The **model's week** is all of its picks added together. Winners are usually bigger than losers. Example with made-up numbers: five picks of $900, $700, $600, −$300, −$200. 3 of 5 won (60%), and the week finished **$1,700**. Repeat that every week and the running total only rises. It never falls from a previous high, so the **worst stretch is zero**, even though some picks lost. That is why a model's hit rate and its weeks up are always shown side by side.

What is the ATS Forward Test?

A continuous, simulated test of automated trading strategies on live market data. Each strategy is tracked from the day it entered the book, and every closed trade is recorded in the trading platform’s database. Nothing is added after the fact and nothing is removed.

Is this real money? Are these real trades?

No. Every result on the site comes from automated strategies running in simulation on live, real-time market data. They are not customer results and not proprietary live-account results. No real capital is at risk in the record you see.

Is it a backtest?

No. Every strategy record on the site is a forward test. A backtest replays history that a strategy may have been built to fit. A forward test starts on a date and records what the strategy does afterwards, on market data that did not exist when it was written. Different strategies began on different dates, so each record covers its own period. The one place past weeks are replayed is the Selection Models section of ATS Research Lab: weeks before a model’s picks were declared ahead of time are labelled as rebuilt there, and only weeks declared in advance count as forward records.

Does a good record mean I will make money?

No. Simulated results do not include real slippage, fill quality, latency, commissions or the pressure of a live account, and they can over- or under-state the effect of things like thin liquidity. Past performance does not indicate future results. Nothing on this site is investment advice.

Will live results match the forward test?

No. Live execution will differ through slippage, fill quality and latency, and the forward test is gross of commissions and fees. Decisions about what to trade, at what size and with what risk are yours alone, and futures trading carries substantial risk of loss.

Which strategies does the Full Forward Test include?

Every strategy that is running, from its first day, with its full record. Strategies that were frozen or placed on probation stay visible so that operational failures are not erased, and nothing is added after the fact or removed.

Where do the strategies run, and what time zone are the times in?

The strategies run on a server (a VPS) in Chicago, so trades are placed and timestamped in Central time. Times on atsforwardtest.com are Central (CT).

How often does it update?

Closed trades and open positions are republished hourly, and the page shows when the record is complete to. Open positions and floating P&L are a live snapshot and stand still when the market is closed, such as on weekends; the closed record is unaffected. Positions are flattened each day at about 3:00–3:05 pm CT, and strategies are re-enabled at about 5:01 pm CT.

What are Trending Days and Snapback Days?

Every session is one of two kinds. On a **Trending Day** price runs one way and keeps going, so the strategies that paid up to get in early did best. On a **Snapback Day** price stretches and comes back, so the strategies that waited for a better price did best. A session that did not lean clearly either way is a **Mixed Day**. Asia, Europe and US each count as a session.

Today’s Call on the Front Page names the kind of day the last completed session was; a session still running is never used. Each card’s Trending or Snapback tag comes from that strategy’s own record: the kind of day on which it has made more a trade. A card with no tag has not traded on both kinds of day yet. The card’s record shows the figures and the number of trades behind each one.

How do I read a strategy card?

- **Net P&L** counts closed round trips only. Open, unrealized profit and loss is excluded; Total P&L adds the current floating result.
- **Profit factor (dollars won per dollar lost)** is gross profit divided by gross loss. “infinite” means no losing trade so far.
- **Worst stretch** is the worst peak-to-trough dip of the closed-equity curve.
- **$/Day** is net P&L per day running.
- **Days running** counts every day the strategy has been running, including days it found no setup and did not trade.
- **NEW** means fewer than 10 days running.
- **Contracts traded** shows the contract range the strategy has actually traded. A strategy that adds to a winning position can never exceed a size it has actually reached before.
- **Micro version** says whether the strategy already trades a micro contract, or whether a micro contract exists for its market.
- **Trending** or **Snapback** is the kind of day the strategy has made more on, from its own record.

What do Awaiting, Observe, Incubator, Qualified, Core and Probation mean?

They describe how long a strategy has run and how much it has traded — **not whether it is any good.** A Core strategy can be losing money.

- **Awaiting** — No closed forward trades yet.
- **Observe** — Fewer than 5 trading days or fewer than 10 closed trades - too little evidence to judge.
- **Incubator** — At least 5 days and 10 closed trades.
- **Qualified** — At least 15 days and 30 closed trades.
- **Core** — At least 30 days and 75 closed trades - the longest records here.
- **Probation** — Record kept public after an operational or risk-control anomaly. Nothing is deleted.

## Platform

What do I need to run a strategy?

NinjaTrader 8. Every strategy and portfolio manager here is built for it, and no other platform is supported.

## The Seed

What is The Seed?

The Seed is only available to Founding subscribers. It includes the top 50 strategies in the forward test, and takes about 5 minutes to install on NinjaTrader 8. Testing takes about a week once the strategies are selected, and deliveries are made every Friday.

## ATS Research Lab and the Full Forward Test

What is the Full Forward Test, and where is it?

It is in ATS Research Lab: every strategy running — not only the ones on the Front Page — with the full record back to the first day, updated hourly, plus measures of what the market is paying for right now. Select “ATS Research Lab” at the top of the Front Page.

How do I get in, and what does it cost?

Sign in with your email. There is no password: we email you a link that keeps you signed in on that device for 30 days. Access is **included with a paid subscription to the ATS Substack**, and that is the only way in. Membership is not required to ask about a strategy.

I just subscribed on Substack. Why can’t I get in yet?

Substack access can take up to 24 hours to reach the members’ area. Sign in with the email address you subscribed with.

Is everything unlocked on day one?

Most of it. From day one: the Full Forward Test, Market Type, Who Fits Today, Calendar & Research and Institutional. Selection Models (Experiments) opens at day 35 and Behavior at day 56 (not before November 23). Your clock starts the first time you sign in and pauses if your subscription lapses. Every section arrives with its full history, computed back to the first day of the forward test, July 26.

## About

Are you an adviser?

No. We are not a registered investment adviser, broker or commodity trading advisor. Nothing on atsforwardtest.com is investment advice, a solicitation, or an offer to buy or sell anything. Decisions about what to trade, at what size and with what risk are yours alone. Trading futures carries substantial risk of loss and is not suitable for every investor.

How do I get in touch?

Email [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com), or send Celan Bryant a DM on Substack.

HYPOTHETICAL OR SIMULATED PERFORMANCE RESULTS HAVE CERTAIN LIMITATIONS. UNLIKE AN ACTUAL PERFORMANCE RECORD, SIMULATED RESULTS DO NOT REPRESENT ACTUAL TRADING. ALSO, SINCE THE TRADES HAVE NOT ACTUALLY BEEN EXECUTED, THE RESULTS MAY HAVE UNDER-OR-OVER COMPENSATED FOR THE IMPACT, IF ANY, OF CERTAIN MARKET FACTORS, SUCH AS LACK OF LIQUIDITY. SIMULATED TRADING PROGRAMS IN GENERAL ARE ALSO SUBJECT TO THE FACT THAT THEY ARE DESIGNED WITH THE BENEFIT OF HINDSIGHT. NO REPRESENTATION IS BEING MADE THAT ANY ACCOUNT WILL OR IS LIKELY TO ACHIEVE PROFIT OR LOSSES SIMILAR TO THOSE SHOWN.

Questions not answered here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).
