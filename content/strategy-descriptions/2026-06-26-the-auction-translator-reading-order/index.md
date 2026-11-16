---
title: 'The Auction Translator: Reading Order Flow In Plain English '
subtitle: A futures market is an auction. Read the auction, master the market. Aggression → absorption → trapped traders → opportunity.
date: '2026-06-26'
updated: '2026-06-26'
url: https://automatedtradingstrategies.substack.com/p/the-auction-translator-reading-order
slug: the-auction-translator-reading-order
post_id: 203596163
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- Auction Translator
- Auction mechanics
- Order Flow
wordcount: 1470
comments: 0
reactions: 4
description: A futures market is an auction. Read the auction, master the market. Aggression → absorption → trapped traders → opportunity.
cover_image: images/285e12b5-e5b8-4f0e-9d71-c4649be43228_1632x964.png
downloads:
- file: downloads/gdrive/auctiontranslator__1U25XPk0HZ0PwO1MkIFkta4ecDKOA9OUb/AuctionTranslator.zip
  source: https://drive.google.com/file/d/1U25XPk0HZ0PwO1MkIFkta4ecDKOA9OUb/view?usp=sharing
---

# The Auction Translator: Reading Order Flow In Plain English 

*A futures market is an auction. Read the auction, master the market. Aggression → absorption → trapped traders → opportunity.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-auction-translator-reading-order) · 2026-06-26 · Strategy Descriptions · paid subscribers

***Important:** ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live. Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading. Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation. There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.*

If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

***Housekeeping*****:**

I often get asked which funded trader program I like best. [TradeDay](https://www.tradeday.com/?a_aid=ATS) has become the standout, and I’m happy to introduce them as a new ATS Partner. Three reasons: 1) they allow automated strategies, 2) daily loss limit is calculated at the end of the day, not intraday; and, 3) once you pass the evaluation, there are no consistency targets, in other words, there’s no daily cap on profit.

[![](images/38246f46-6f47-4b33-93ed-61512ce6b761_2872x547.png)](https://www.tradeday.com/?a_aid=ATS)

*Disclosure: This is an ATS partner link. I may receive compensation if you sign up through it.*

Okay, let’s get into it…

---

#### Auction Mechanics

Say ‘auction’ and most people picture a room, a gavel, one object, a crier, a crowd, a lucky number paddle, bidding the price up until nobody goes higher. Tulips, gold coins, a rare map: one thing, one direction, one winner, and it’s over.

A stock index future is traded on an auction that works nothing like that. It’s one standardized contract on a whole index, the S&P 500 (ES), the Nasdaq-100 (NQ), and thousands of traders buy and sell it at the same time. Anyone can sell, anyone can buy. Buyers post bids, sellers post offers, both sides at once, continuously.

Economists refer to this as a <mark>continuous double auction</mark>.

Double means both sides quote at once. A tulip auction has one seller and a room of buyers pushing the price up. A futures market has buyers posting what they’ll pay and sellers posting what they’ll take, at the same time, either side free to hit the other. Continuous means it never stops.

Inside that, a trade happens one of two ways. You can rest an order and wait or you can cross the spread and take, lifting offers or hitting bids. Only the second one moves price. The count is always even, the same number bought as sold. The market doesn’t fall because there are more sellers, but because sellers are crossing to hit bids while buyers sit and wait.

This is the world of order flow.

Order flow is the record of which side is doing the crossing.

#### From The Pit To The Algorithm

![](images/0d928a0e-7565-462a-a87b-486e3d2f1115_1672x941.png)

For most of its history you could visually **see** the auction. Traders stood in a pit, wore colored jackets to mark their respective firm, and shouted at each other and/or signaled orders by hand. Outsiders saw chaos, but it was price discovery out loud. A good floor trader could read the room, see who was desperate, where the size sat, when a push was failing, and traded that read. Order flow on the floor.

Then the flow moved off floor.

Globex launched in 1992, electronic volume took over through the 2000s, and the pits closed for good around 2020 and 2021. The auction itself didn’t disappear,<mark> it was automated.</mark>

Now exchanges use [matching algorithms](https://www.cmegroup.com/education/matching-algorithm-overview) to do what the pit broker used to. When your order arrives, it decides which orders get filled and in what order. The algorithm allocates the fills. The auction still sets the price.

That’s the problem for the average trader. The auction is **louder than ever**, but it’s electronic, fast, and buried inside a flow of matched trades and volume. NT8’s [order flow volumetric](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?order_flow_volumetric_bars.htm) bars (footprint) chart rebuilds the order flow.

The trouble is reading that rebuild live.

**The indicator I’m going to share with you today is an Auction Translator.** It does the reading for you. It watches the order flow on every bar, recognizes the auction events a floor trader would have felt, and names them (in plain English), right on the chart. Instead of “delta −340, POC 30142.25,” you see: **Selling absorbed. Price rising.** Absorption that holds usually resolves in the direction the absorbing side wanted.

That’s the difference between more data and *a read.*

This indicator does for you what years on the floor used to do: it names what’s happening while it happens, so you learn to see it yourself. On the strongest setups it’ll also name a trade idea on the bar.

#### What It Puts On Your Chart

It starts with a panel in the upper left hand corner of the chart. That panel provides you with the following:

<!-- paywall-break: everything below was behind the subscriber paywall -->

![](images/a3a351b9-0903-4e5f-9f99-723d612af383_1380x504.png)

**Event tags, on the bars.** As the order flow prints recognizable patterns, the translator stamps the bar with the auction event, and a color-coded key explains each one:

![](images/47a44eca-440b-49e6-8471-9395010e845a_1320x900.png)

This is the language of auction-market theory. The Auction Translator’s job is to spot them in real time and put them in context.

The real edge isn’t any single tag. It’s the **sequence**. The translator is built to surface the **causal** chain:

**<mark>Aggression → absorption → trapped traders → opportunity</mark>**

Possible read: Buyers lift aggressively, but the offers keep refreshing (possible iceberg) and the buying gets absorbed. The auction won’t accept higher. Price turns, and the late longs are offside. Their exits become fuel for the move down. The translator walks you through that, tag by tag, so you *see* it form instead of hearing it explained after the fact. On the highest-conviction setups it’ll even name the read on the bar, *short the lower-high*, *fade the sweep*.

**Here’s an example chart:**

> ![](images/285e12b5-e5b8-4f0e-9d71-c4649be43228_1632x964.png)

*Note: The numbered setups, the boxes drawn around the bars, and the caution flag aren't part of the indicator. I’ve added those here to show how I read this session.*

The indicator itself renders three things: the running panel top-left (STATE, CONTEXT, ACCEPT, STORY, EVIDENCE, MEANING, WATCH, refreshed every bar), the event tags stamped on the bars, and the color-coded key bottom-left. The trade idea is real, it's the panel's own TRADE IDEA line. The boxed setups built around it are mine, drawn to teach. They're one way to act on the read, not the only way, and not anything the indicator fires for you.

This isn’t a buy/sell arrow, and that’s deliberate. What it gives you is **context**. A faithful read of what the auction is doing and which side has the cleaner logic, so your decisions start from a true baseline picture instead of a hopeful one. It tells you the story. You still trade the chart.

I’m developing this indicator using file loops and would love to publish a v2 in late summer.

Questions, comments, concerns: send them in so I can add to the next update.

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)

May your tape stay rhythmic, the breakouts clean, and the momentum strong.

Go trade!

---

### Installation Instructions

#### [Download the Auction Translator here.](../../../downloads/gdrive/auctiontranslator__1U25XPk0HZ0PwO1MkIFkta4ecDKOA9OUb/AuctionTranslator.zip "source: https://drive.google.com/file/d/1U25XPk0HZ0PwO1MkIFkta4ecDKOA9OUb/view?usp=sharing")

The Auction Translator is a NinjaTrader 8 indicator, not a strategy. It needs an Order Flow Volumetric data series to run—I run it on 5 minute. If it isn’t on a volumetric chart it’ll say so on screen: right-click the chart, go to Data Series, and set Type to Order Flow Volumetric.

It’s a compiled, licensed build, so you install it as a NinjaScript Add-On. There’s no source file to compile by hand.

### Install

1. Download the `.zip` from the link above. Keep it zipped. Do not unzip it.
2. In the NinjaTrader Control Center, go to `Tools > Import > NinjaScript Add-On`.
3. Select the downloaded `.zip` file and complete the import. NinjaTrader compiles it automatically.
4. Right-click any chart, choose `Indicators`, and confirm it appears as:

```
AuctionTranslator_LIC
```

### License Key

This build is license-gated. Add it to a chart, open its settings, and paste your key into the **License Key** field (the first input). Without a valid key it won’t run. If you don’t have a key, reply to this post or email [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

Once the key is in, drop it on a 5-minute Order Flow Volumetric chart and the panel, the on-bar tags, and the key appear on their own.

A note on versions: this package was built on NinjaTrader 8.1.7.2. If the import throws an error, update NinjaTrader to 8.1.7.2 or later and try again.

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**
