---
title: 'Revisiting Automated Trading Strategy 1: Capital Efficiency With Persistent Filters'
subtitle: The holy grail isn’t just a strategy that wins. It’s a strategy that wins fast and gets out.
date: '2026-01-30'
updated: '2026-04-14'
url: https://automatedtradingstrategies.substack.com/p/revisiting-automated-trading-strategy
slug: revisiting-automated-trading-strategy
post_id: 184870158
type: newsletter
section: Newsletter
audience: everyone
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- strategy 1
strategies:
- '1'
wordcount: 1088
comments: 0
reactions: 15
description: ATS | Automated Trading Strategies
cover_image: images/01483b0a-6b9e-4f93-a088-791a8a5326c9_3044x1654.png
downloads:
- file: downloads/gdrive/strategy1-enhanced-licn__1vqMs1bqe3wFtBqk8x8qBb05eZZbwaTht/Strategy1_Enhanced_LICN.zip
  source: https://drive.google.com/file/d/1vqMs1bqe3wFtBqk8x8qBb05eZZbwaTht/view?usp=sharing
---

# Revisiting Automated Trading Strategy 1: Capital Efficiency With Persistent Filters

*The holy grail isn’t just a strategy that wins. It’s a strategy that wins fast and gets out.*

> [Original post](https://automatedtradingstrategies.substack.com/p/revisiting-automated-trading-strategy) · 2026-01-30 · Newsletter · free

**RISK DISCLOSURE**

*Trading futures involves substantial risk of loss and is not suitable for all investors. Past performance is not indicative of future results. The strategies discussed are for educational purposes only. You could lose more than your initial investment. Only trade with capital you can afford to lose. ATS does not provide financial advice.*

---

## Strategy 1: The Original

Strategy 1 is where ATS began. [Originally published](../../strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md) on January 14, 2021, it’s a momentum-based approach that captures directional price movements by combining trend analysis with volume-weighted price action.

The logic is simple:

**Indicators:**

- Linear Regression (14-period) — fits a straight line to recent prices, identifying trend direction
- Volume Weighted Moving Average (14-period) — like a simple moving average, but gives more weight to price moves on higher volume

**Entry Rules:**

- When Linear Regression crosses ABOVE VWMA → Enter LONG
- When Linear Regression crosses BELOW VWMA → Enter SHORT

Strategy 1 was never a top performer. I gave it away as an example of how ATS strategies work. But something interesting happened over the years. As we collected forward test data—hundreds of trades across multiple instruments—patterns emerged. The raw strategy had edge, but it was bleeding profit in predictable, persistent ways.

Follow the bleed.

Certain times of day. Certain weeks of the month. Certain market conditions. What if we could keep the winning trades and filter out the losers?

The more I use automated trading strategies in my trading plan, the more I gravitate toward strategies with high capital efficiency characterized by high profit per trade and low trade duration.

C**apital efficiency =** profit per unit of time at risk. It’s a multi-dimensional risk metric disguised as a performance metric.

![](images/328f2f78-4369-4a29-a19b-297b48d7c763_906x269.png)

The holy grail isn’t just a strategy that wins. It’s a strategy that wins fast and gets out.

Strategy 1 Enhanced comes with a set of filters designed to do exactly this. Before I get into what those filters are, here’s a one-year backtest on 35-minute bars:

**1 NQ contract (January 2025 – January 2026, 35-min bars):**

- Net Profit: $61,660
- Trades: 146
- Profit Factor: 1.59
- Max Drawdown: $10,400
- Win Rate: 48%
- Profit per Trade: $422

Keep in mind, there are many configurations to test depending on what you’re looking for. I know one subscriber who’s had success trading only the best hour for any given strategy.

## The Enhancement Philosophy

So here’s the real goal of Strategy 1 Enhanced—and the entire Enhanced series, which will be published over the next six months: **add standard features to all 100+ strategies published on ATS**. These aren’t optimizations chasing past performance. These are structural filters based on persistent market characteristics.

A persistent pattern is one rooted in structural market behavior—something that has a reason to exist and a reason to continue existing. Institutional trading schedules. Options expiration cycles. Liquidity patterns tied to global market hours.

A non-persistent pattern is one that appears in historical data but has no structural foundation. It’s noise that happened to cluster. These patterns decay. They stop working. They get arbitraged away.

You might forward test a strategy and discover it crushes it on Tuesdays but loses money on Fridays. Tempting to add a “Tuesday only” filter, right? Been there, made you watch. If you’ve been following this newsletter, you know how many times I tried this. What I found after as many failed attempts is that day-of-week effects are structurally weak. They don’t persist. Instead, they follow a rotational pattern—what worked last quarter doesn’t work the next.

Compare that to time of day, which is highly persistent. The European session behaves differently than the Asian session because different institutions are active, different liquidity is available, and different information is flowing. These are structural realities.

Here’s how I would rank each filter by persistence:

![](images/e93440cd-e017-4bdb-86a1-81d391aabf29_906x450.png)

The more persistent the filter, the more confidently it can be deployed.

**The Enhancements**

**Direction Filtering-** Strategy 1 Enhanced includes toggles for AllowLongs and AllowShorts, plus UseAdaptiveDirection, which lets the HMM regime determine which direction is favorable at any given time.

**Session / Time of Day Filtering-** Strategy 1 Enhanced includes session start and end time parameters. Recommended default: 8:30 AM – 3:00 PM ET.

**Week of Month Filtering-** Strategy 1 Enhanced includes toggles for Week 1 through Week 5. Disabled by default, but available for those who want to experiment.

**Market Regime (Hidden Markov Model)-** This is the most sophisticated filter—and the one that delivered the biggest gains. It’s only available for strategies with sufficient forward test data to learn from, like Strategy 1. You’ll also find it on [Strategy 2 Enhanced](../2026-01-08-automated-trading-strategy-2-updated/index.md).

Strategy 1 Enhanced includes HMM regime filtering with multiple modes:

- TimeOnly — uses hour-of-day scores
- VolatilityOnly — uses ATR-normalized regime detection
- TimeAndVolatility — combines both (best performer)

The more persistent the filter, the more confidently it can be deployed.

## The Recommended Configuration

Strategy 1 Enhanced organizes all parameters into logical groups:

![](images/969c9481-3245-40da-ab93-215039460b10_906x486.png)

The data series or bar calculation you use is up to you. Some traders prefer longer bar duration, others prefer shorter. I ran this strategy for one day on a 1 minute data series and made $2,700 (just for shits and giggles)—that’s on 1 NQ contract. Will that happen every day—absolutely not, but there’s potential.

And these are the parameters used in the example above:

![](images/a32e31f6-c973-4831-ba2f-d8330336f21e_596x1212.png)

*14 min chart*

There’s a lot to play with here. For instance, you could increase the HMM score to 2 or lower it to -2. You could turn Adaptive Direction off. You could use a week of month filter (weeks 2 & 3 generally see the most action).

---

## Getting Started

1. Import Strategy 1 Enhanced into NinjaTrader 8
2. The defaults are pre-configured to the recommended settings
3. Run a backtest to verify performance on your data
4. Optionally, disable filters to see baseline performance
5. Use Strategy Analyzer to test alternative configurations. This is just the beginning.

---

## Download Strategy 1 Enhanced Below

**[Download Strategy 1 Enhanced](../../../downloads/gdrive/strategy1-enhanced-licn__1vqMs1bqe3wFtBqk8x8qBb05eZZbwaTht/Strategy1_Enhanced_LICN.zip "source: https://drive.google.com/file/d/1vqMs1bqe3wFtBqk8x8qBb05eZZbwaTht/view?usp=sharing")**

This strategy is available to licensed subscribers. This is the same license you will use for all strategies and APMs. Send me a Substack DM or email with a request. The license expires with the subscription.

### Installation Instructions

1. Click on the link above to download the file
2. Download the Strategy to your desktop, keep it in the compressed .zip file
3. From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On
4. Select the downloaded file from your desktop

If you’ve never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here.](https://ninjatrader.com/support/helpGuides/nt8/?running_a_ninjascript_strategy.htm)

Questions? Reply to this post or reach out directly.
