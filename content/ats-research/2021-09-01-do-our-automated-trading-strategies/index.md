---
title: 'Do Our Automated Trading Strategies Work On Cryptocurrency?  '
subtitle: 'Last year, Strategy 24 and 26 made a little over $150K combined trading BTC/USD and BTC/EUR. '
date: '2021-09-01'
updated: '2023-02-09'
url: https://automatedtradingstrategies.substack.com/p/do-our-automated-trading-strategies
slug: do-our-automated-trading-strategies
post_id: 39725740
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1402
comments: 0
reactions: 1
description: Last year, Strategy 24 and 26 made a little over $150K combined trading BTC/USD and BTC/EUR
cover_image: images/242fb3f7-5fd6-427d-9ebf-6f326affa870_959x639.jpg
---

# Do Our Automated Trading Strategies Work On Cryptocurrency?  

*Last year, Strategy 24 and 26 made a little over $150K combined trading BTC/USD and BTC/EUR.*

> [Original post](https://automatedtradingstrategies.substack.com/p/do-our-automated-trading-strategies) · 2021-09-01 · ATS Research · paid subscribers

Our goal is to find the holy grail of trade strategy. To do that, we focus on one instrument for comparison: Nasdaq futures contracts (NQ). Naturally, people want to know if the strategies work on other asset classes and one of the most common questions we get asked is: ***Do Your Automated Trading Strategies Work On Cryptocurrency?***

Two posts I’ve written about crypto are:

[An Argument Against The Ban of Bitcoin: Bitcoin Represents a Threat to The Permanent State, Not America](https://www.celanbryant.com/2019/07/if-us-bans-bitcoin-it-will-1-be-threat.html)

[Bitcoin Valuation: $4 Million](https://seekingalpha.com/article/4133818-bitcoin-valuation-4-million)

So, I’m a big fan of all things crypto — especially bitcoin and doge. Bitcoin because it was first to market; doge because it’s what you use when bitcoin’s price goes through the roof and processing fees have to catch up. In other words, doge is a great range trade that you can buy for pennies. I also own a few other crypto like BCH, LTC and ETH.

The crypto universe is large, so we decided to focus on the following crosses for the backtest:

BCH/EUR

BCH/USD

BTC/EUR

BTC/GBP

BTC/USD

ETH/EUR

ETH/USD

LTC/EUR

LTC/USD

We also decided to only test on our best strategies over the time period July 2, 2020 to July 2021 (1 year). So we’ll be testing Strategies: 17, 20, 24, 25, 26, and 29 for one year on a 30 minute data series.

For links to all strategy descriptions click [here.](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)

---

![](images/7aff5840-d893-49aa-a0f3-4feb53ac0974_900x675.jpg)

### **Full backtest results are below, but these are our findings:**

**1) The strategy with the highest combined net profit across all crypto cross-pairs:** [Strategy 24](../../strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md), but it has a high degree of risk as measured by max drawdown. Max drawdown is nearly 3x higher in some cases.

**2) The strategy with the highest combined avg profit factor across all cross-pairs:** [Strategy 26](../../strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md) (exit on close). We like this strategy the best since it combines a high profit factor with a low drawdown.

**3) The crypto with the most wins across all strategies:** BTC, specifically BTC/USD & BTC/EUR

**4) The crypto cross pair with the highest profit factor in any one strategy:** BTC/EUR. This isn’t a surprise. EUR is a strong currency, but not as strong as its big sister GBP or cousin USD. So when the value of BTC goes up, USD and GBP have more strength to maintain pricing than EUR. In other words, EUR is not as vulnerable to the impact of central bank manipulation. The pecking order is GBP, USD, EUR and this plays out in the overall volatility of cross pairs as well.

**Summary:** If you can only trade one cross pair with our strategies, it should be BTC/EUR (BTC/USD is a close second) using [Strategy 26](../../strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md) (with an exit on close). If you can afford to trade more than one cross pair, and you’re looking for premium in exchange for a higher degree of risk, we recommend [Strategy 24](../../strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md) and [Strategy 26](../../strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md) on BTC/USD and BTC/EUR. Last year, [Strategy 24](../../strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md) and [Strategy 26](../../strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md) (with an exit on close) made a little over $150K combined trading BTC/USD and BTC/EUR.

---

## Crypto Backtest Results

All backtests are performed on NinjaTrader 8 using Coinbase data (Coinbase only provides minute data). Click [here](https://ninjatrader.com/ConnectionGuides/Coinbase-Connection-Guide) for a link on how to connect to Coinbase using Ninjatrader 8.

Our primary performance indicators are profit factor, net profit and percent profitable. We’re also looking at the number of trades (a low number tends to skew results) and max drawdown (as a measure of risk). You can also think of max drawdown as the least amount you *should have* to trade the strategy.

**Performance Indicator Definitions**

1. **Trades** - The number of trades used in the backtest to analyze performance.
2. **Drawdown** - This refers to the maximum drawdown statistic, which provides you with information regarding the biggest decrease (drawdown) in account size experienced by the strategy. Drawdown is often used as an indicator of risk.

   *Drawdown = single largest Drawdown*

   As an example, your account rises from $25,000 to $50,000. It then subsequently drops to $40,000, but rises again to $60,000. The drawdown in this case would be $10,000 or -20%. Take note that drawdown does not necessarily have to correspond to a loss in your original account principal.
3. **Percent Profitable** - This is a metric that shows the number of winning trades divided by the number total trades.
4. **Net Profit** - The net profit made on the strategy for the backtest.
5. **Profit Factor** - Gross Profit divided by Gross Loss

   ---

**[Strategy 17](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md)**

Highest profit factor is BCH/EUR at 1.17, but highest net profit is $11,528 from BTC/USD on roughly 600 trades. On the whole, **we do not recommend this strategy.**

![](images/bfc5f7c5-3192-4718-bbe5-c8dc2c128a6a_897x257.png)

**[Strategy 20](../../strategy-descriptions/2021-06-17-automated-trading-strategies-16-22/index.md)**

The highest performing crypto for this strategy was BTC/EUR by far with 1.97 profit factor, 52% profitability, $17K in net income and max drawdown of $2,413, which is impressive. The only issue is that we’ve only got 139 trades for the year.

![](images/bc4d876d-6349-4cf1-b212-65f268c4cf7b_888x254.png)

**[Strategy 24](../../strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md)**

Strategy 24 has the highest combined net profitability. Every cross pair has positive net profit. The highest cross pair for net income is BTC/EUR at $40K. It also has a profit factor of 1.40. However, max drawdown is high at $14.6K. In other words, you need at least $15K to trade.

![](images/03ffe0b7-5cde-42a5-9765-741d570f5aa4_903x249.png)

**[Strategy 25](../../strategy-descriptions/2021-08-04-automated-trading-strategy-25/index.md)**

Strategy 25 is also consistently profitable across the board, with the highest profitability in BTC/EUR. The crypto pair with the highest profit factor at 1.75 is ETH/EUR, but total net profit is only $2.5K.

![](images/da37f188-47d6-4379-9f33-e249179c26e1_887x249.png)

**[Strategy 25 (exit on close)](../../strategy-descriptions/2021-08-04-automated-trading-strategy-25/index.md)**

Strategy 25 is usually no exit on close. That is, the strategy description tells you “do not exit on session close”. The results below are from Strategy 25, with one exception, it **does** exit on close. So when you pull this strategy up, you need to make sure the “exit on session close box” is checked.

Strategy 25 boasts one of the highest combined total net profit at $114K and has a lower max drawdown than Strategy 24.

With approximately 1 trade per day, each pair could be traded for a total of approximately 10 trades per day or 3,380 trades per year. At the top of the crypto pack is BTC/USD, with net profit of $37K and a profit factor of 1.37. You could also just trade BTC/EUR, BTC/GBP and BTC/USD for the bulk of the net profit and approximately 1,000 trades per year. This would greatly increase profit per trade.

![](images/6e02aba8-1da5-4740-95cb-91b5e2178406_896x247.png)

**[Strategy 26](../../strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md)**

Strategy 26 also performed well across the board, but with BTC/EUR and BTC/GBP in particular. BTC/EUR and BTC/GBP have profit factors of 1.58 and 1.54, respectively. Percent profitability is lower, however, max drawdown is slightly lower as well.

![](images/976a552f-6967-44ac-87dd-4bde1034626d_894x249.png)

**[Strategy 26 (exit on close)](../../strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md)**

Strategy 26 **does** exit on close, however, the following results are what strategy 26 would be if it **did not** exit on close. It appears to enhance the performance of the strategy. In other words, if you don’t exit at the end of the day and just let the strategy continue through end of day close, it performs better. It doesn’t just perform better on net profitability, but on max drawdown as well, which is unexpected.

![](images/ccd15d02-210b-49eb-b1f8-2be49d9c76d9_870x247.png)

**[Strategy 29 (no exit on close)](../../strategy-descriptions/2021-08-10-automated-trading-strategy-29/index.md)**

Strategy 29 has a combined positive net profit, however, max drawdown is considerably high given the profitability. We do not recommend this strategy for trading with crypto.

![](images/4fd32bc3-0c7e-43b8-b06a-47b7625dd77d_868x247.png)

For links to all strategy descriptions click [here.](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)

---

## **What’s Next**

We will continue to monitor the crypto space. It is important to note that we back-tested all strategies using a 30 minute data series. This may be the cause of low net profit for LTC, ETH and BCH. Our next article on crypto will retest crypto pairs on our best strategies using a 1 minute data series. We hope to publish this research around the end of October.

---

## Does learning about crypto get us closer to the holy grail?

Not directly, but the holy grail of trade strategy should work well across asset classes, not just NASDAQ futures or crypto. That’s why we’re going to look at stocks next, specifically stocks on the NASDAQ index. Since strategy 24 and 26 did so well with crypto and futures, we will be paying close attention to their performance with stocks.

To read more about our goals and how we define the holy grail of trade strategy, click [here](../../pages/about/index.md).
