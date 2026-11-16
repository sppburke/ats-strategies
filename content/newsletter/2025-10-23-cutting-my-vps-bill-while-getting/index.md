---
title: 'Cutting My VPS Bill While Getting Closer to CME: My 3-Machine Setup for 200+ Futures Strategies'
date: '2025-10-23'
updated: '2025-10-25'
url: https://automatedtradingstrategies.substack.com/p/cutting-my-vps-bill-while-getting
slug: cutting-my-vps-bill-while-getting
post_id: 176673730
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 3083
comments: 2
reactions: 4
description: 'Important: There is no guarantee that ATS strategies will have the same performance in the future.'
cover_image: images/95e44044-6e3f-4801-969a-e4d1e8ea4704_600x337.gif
---

# Cutting My VPS Bill While Getting Closer to CME: My 3-Machine Setup for 200+ Futures Strategies

> [Original post](https://automatedtradingstrategies.substack.com/p/cutting-my-vps-bill-while-getting) · 2025-10-23 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trading strategy. This is strictly for learning purposes.*

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

I’m on a quest for the holy grail of automated trading. Questions? Check the [FAQs](../2022-05-26-frequently-asked-questions/index.md) or feel free to reach out directly:

[AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

ATS Subscribers can also reach me directly via Substack’s direct messaging service on ATS Chat.

> **[Subscriber chat on Substack](https://automatedtradingstrategies.substack.com/chat)** — live chat, not part of this archive

---

![](images/f4e827bd-939a-4348-bac5-5e1340b7f082_360x150.webp)

Two years ago, I wrote a post about [setting up your own forward test](../../ats-research/2023-12-17-updated-how-to-set-up-your-own-forward/index.md). A critical part of that setup is the VPS (Virtual Private Server). I’ve talked to many of you about this, but I’ve never tackled the decision-making process head-on.

Why now?

There have been a number of innovations made in the VPS space since I wrote that first post. Some features weren’t even available to retail traders. Over the years, I’ve also learned more about how the **platform and data provider** you use can influence the decision of which VPS service works best for you. Since I’m finalizing my own migration from 4 machines down to 3 across different vendors (each vendor for a different advantage), I thought I’d share the final planned set-up with you.

Ultimately, the vendor you decide to go with depends on your trading system—what instruments you trade, how *many* instruments you trade, the # of strategies you have enabled. If you only trade longer term/overnight trades, then all you may need is a low budget VPS with locations next to the exchange of the instruments you trade. But for those of us that like to dabble in high frequency and/or order flow trading, the decision becomes part of your risk management strategy, especially if you’re trading more than one instrument. Whatever the case, there are many variables that go into the decision process, but only four variables that really matter.

**I don’t proclaim to have the best answer, but this where I’m at after two years of using various vendors. I’d love to hear your thoughts/suggestions in the comments or via email.**

Let’s get into it…

#### The Only Four Variables That Matter For VPS Vendor Selection

If you’re running automated strategies on CME futures, I recommend getting a VPS. A VPS is a 24/7 remote computer in a professional data center that ensures your strategies run without interruption.

**I know some of you don’t feel this step is necessary in the forward test set-up process**, but what I have found is that it is very difficult to create an environment that you can count on to run 24/7. I can’t tell you how many times I’ve created a portfolio of strategies only to have some type of system issue that requires me to rebuild the portfolio. It is a truly humbling experience, especially when it happens again (and again). The virtual server mitigates this risk. It’s like having your very own back office.

Your laptop is fine if you’re starting out and want to get a feel for things, but sooner or later power failures, reboots, and issues with residential internet uptime will cost you both time *and* money. The biggest issue for me is that it hurt the credibility of trade data, which by extension, undermines my analysis.

Great, so you’re thinking about getting a VPS, now what?

Choosing the right VPS isn’t about finding the cheapest provider. It’s about understanding **four critical variables** and how they interact for your specific trading approach.

When selecting a VPS for automated strategies, these are the only variables that really matter:

<!-- paywall-break: everything below was behind the subscriber paywall -->

1. **CPU Single-Thread Performance** (the bottleneck)
2. **Core Count** (parallelization for multi-instrument trading)
3. **Latency to CME** (Aurora vs. Chicago vs. elsewhere)
4. **Backup Policy & True Cost** (the hidden wildcard)

Everything else—RAM, storage, bandwidth—is secondary for strategy execution. Let’s break down each variable and how it impacts strategy performance.

Before breaking down these four variables, I want to have a quick geography lesson. There are two distinct “Chicago” ***locations*** that matter for trading, and they are absolutely not the same thing.

First, there’s Aurora, IL—the CME Group’s **primary data center** and co-location facility located at 2905 Diehl Rd, about 40 miles west of downtown Chicago. This is where the actual trade matching engine runs. When people talk about “co-location,” they mean your server is physically in the same building as this matching engine. **This is the ‘holy grail’ of low latency for futures trading.**

Then there’s downtown Chicago, home to other major data centers like the famous Equinix CH1/CH2/CH4 facilities at 350 E Cermak Rd. These buildings are absolutely massive interconnection hubs; critical infrastructure for all kinds of financial services. But they are NOT the same as the CME’s Aurora facility. A VPS in downtown Chicago (Cermak) is physically 40 miles away from the matching engine in Aurora.

When most VPS providers advertise “Chicago” location, they typically mean downtown Chicago (Equinix Cermak facilities), NOT Aurora co-location. Only providers explicitly stating “Aurora,” “CME Aurora DC3,” or “CME co-location” are actually in the same buiding as the matching engine. This distinction is worth thousands of dollars per year in performance difference if you’re running latency-sensitive strategies.

Okay, with that in mind, let’s look at CPU performance.

#### Variable 1: CPU Single-Thread Performance

This variable is platform specific. For example, as I understand it, NinjaTrader 8 uses a per-instrument threading model. This means each instrument (ES, NQ, YM, etc.) gets its own dedicated thread, and all calculations for that instrument—every strategy, every indicator—run on ONE CPU core. You cannot “throw more cores” at a single instrument to make it faster. If you run 50 strategies on ES only, they all compete for Core 1. Other cores sit idle while that one core does all the work, which creates a bottleneck.

So the main benchmark to look for in this area is the PassMark Single Thread Rating (STR). This is a benchmark that measures how fast one CPU core can process instructions—the only CPU metric that matters for per-instrument performance in NT8. Budget VPS providers score roughly 1,800-2,000 on the PassMark STR. High-performance VPS providers scores range 4,200-4,700 on the PassMark STR. That’s more than double the single-thread performance.

**What difference does this really make?** During an 8:30 AM economic release when 12-15 strategies fire orders simultaneously, a slow CPU creates a 2-3 second lag as strategies queue up waiting for that one slow core to process each calculation in sequence. With a fast CPU, all strategies process *in real-time (what!)* with instant execution. Likewise, when you’re scalping and every tick matters, that 2-3 second delay can be the difference between a profitable fill and a missed opportunity.

The optimal range for serious trading is above 4,000, and elite Aurora-class providers are now offering CPUs above 4,500.

#### Variable 2: Core Count (Parallelization Strategy)

While each instrument is locked to a single core (as we just discussed), NinjaTrader CAN distribute multiple instruments across multiple cores. This is where core count starts to matter.

If you’re trading ES, NQ, and YM simultaneously, NT8 can assign Core 1 to handle all your ES strategies and the ES data feed, Core 2 to handle all your NQ strategies and data, and Core 3 to handle YM. Core 4 typically handles system overhead, Windows processes, and everything else running in the background. Each instrument gets its own dedicated processing lane.

The good news is that strategies are idle. Most of the time, they’re scanning for setups, monitoring conditions, or simply waiting. Out of the 200+ strategies I run on a daily basis, it is rare that more than 30% are in a trade.

During regular hours, CPU usage hovers around 15-25% with RAM at roughly 2.5 GB. When that 8:30 AM news spike hits and 12-15 strategies fire, CPU peaks at 40-55% and RAM climbs to about 3.0 GB. After hours when the market is quiet, CPU drops to 5-10% and RAM settles around 2.2 GB.

So the core count decision should be based on how many instruments you trade simultaneously, NOT how many strategies you run. This was a big ah-ha moment for me because it meant that if I’m focused on just ES and NQ (two instruments), a 2 vCPU machine with FAST cores is more effective—and cheaper—than a 4-6 vCPU machine with SLOW cores. However, if you’re trading ES, NQ, YM, and CL simultaneously (four instruments), then 4 vCPU starts making sense because each instrument gets its own processing lane.

#### Variable 3: Latency to CME (Aurora vs. Chicago Geography)

NinjaTrader uses Continuum, which is powered by CQG for both market data and order routing. This isn’t just a technical detail; it factors into **total execution time**. When you fire an order from a strategy, it doesn’t go directly to CME. Instead, the order follows this path:

**NT8 Strategy → CQG Gateway → CME Globex Matching Engine**

You’re making *two* hops, not one, and both matter for total execution time. This is where Aurora location becomes interesting for NT8 users specifically.

CQG operates gateways in both Aurora, IL (at the CME DC3 co-location facility) AND downtown Chicago (at 350 E. Cermak). If you place your VPS in Aurora with a cross-connect to CQG, you’re minimizing BOTH hops. The first hop from your VPS to the CQG gateway happens in sub-microseconds over the cross-connect, and the second hop from CQG’s gateway to the CME Globex matching engine also happens in sub-microseconds because they’re on the **same campus.**

A cross-connect is a short, **private physical** link inside the Aurora data center between two parties’ server racks—in this case, between your VPS provider’s rack and CQG’s rack. It keeps all your trading traffic off the public internet and on a dedicated, ultra-low-latency path.

#### Do I Neeeeeed Aurora?

Aurora makes sense if your strategy holds positions for less than 10 seconds—true scalping where you’re in and out in a handful of ticks. It matters if your edge depends on being first in the order queue, where getting your order to the matching engine 1-2 milliseconds faster than someone else actually changes your fill price. And it’s critical if you’re executing during high-volatility events where prices are moving multiple ticks in the span of microseconds.

But here’s what that means for the vast majority of automated strategies: if you’re swing trading or holding positions for more than one minute, downtown Chicago at 1-2ms is MORE than sufficient. The 40-mile distance doesn’t matter when you’re holding for minutes or hours. If you’re running news-based strategies with holds longer than 30 seconds, Chicago is fine—the price movement during that hold time completely dwarfs any latency difference. And if you’re holding overnight positions, latency is essentially irrelevant.

#### Variable 4: Backup Policy & True Total Cost (The Hidden Wildcard)

When you’re running 200+ strategies across multiple machines, something WILL go wrong eventually. A Windows update forces a reboot during market hours. NinjaTrader crashes during a data feed issue. A strategy configuration gets corrupted in the database. You accidentally delete a workspace file while cleaning up old files. I’ve experienced all of these.

Without automatic backups, you’re rebuilding from scratch. With 200 strategies distributed across 4 machines, that’s 10+ hours of downtime. I learned this the hard way twice before I made backups non-negotiable. The cost of a backup add-on ($10-15/month) is nothing compared to the cost of one missed trading day while you rebuild everything from memory.

When I started comparing VPS providers, I made a critical assumption. Like expecting a hotel room to have running water, I expected automatic backups. This is not the case.

TradingVPS advertises a $49/month plan with impressive specs, but once you add the backup add-on (which is absolutely necessary and they even mark as “Recommended”), you’re looking at $60-$70/ month. Meanwhile, FXVM offers 2 vCPU with 4 GB RAM and 90 GB storage for $50/month with backups INCLUDED. For some traders, I’m sure FXVM is actually cheaper when you account for true total cost, even though it has fewer cores on paper.

**These four variables don’t exist in isolation—they interact and force trade-offs:**

**Scenario A: Speed-Focused (Aurora Required)**

- You’re scalping ES with 5-second holds
- Need: Aurora proximity (<1ms), fast CPU (Ryzen 9)
- Trade-off: Accept paying extra for backups OR manage manual backups
- Cost: ~$74-130/mo per machine

**Scenario B: Cost-Optimized (Chicago Sufficient)**

- You’re running swing strategies with 5-minute+ holds
- Need: Fast CPU (Ryzen 9), included backups, 2 cores
- Trade-off: Accept 1-2ms latency instead of sub-1ms
- Cost: $50-70/mo per machine

**Scenario C: Multi-Instrument Heavy (4+ Instruments)**

- You’re trading ES, NQ, YM, CL simultaneously
- Need: 4-6 cores, fast CPU, included backups
- Trade-off: Higher cost per machine OR sacrifice Aurora proximity
- Cost: $99-120/mo per machine

**Scenario D: Risk Distribution (Multiple Vendors)**

- You don’t want all eggs in one basket
- Need: 3 machines across 3 different vendors
- Trade-off: More complexity to manage, mixed backup policies
- Cost: Variable, optimized per use case

Over time I’ve evolved into Scenarios B & D.

Currently, I use ChartVPS, which is fine, but I’d like to see if using an Aurora based VPS will make a difference with high frequency and order flow based strategies, especially since the price is the same—if not better—given the hardware. So I’ll be keeping two machines in Chicago for now, but I’ll be migrating one machine to Aurora.

### The Planned Set-up

After much research, I’ve decided to go with [TradingFXVPS](https://tradingfxvps.com/which-vps-location-offers-the-lowest-latency-to-cme/#where-is-cme-actually-located-and-why-every-millisecond-matters?) Aurora. TradingFXVPS explicitly advertises “*CME Aurora Trading Servers customized solutions for platforms like Rithmic, CQG, CTS, and Trading Technologies*.” For NT8 users running Continuum (CQG), this is critical because:

- **CQG infrastructure support**: Designed for CQG connectivity in Aurora
- **Better specs**: 4 cores vs 2 cores
- **CPU transparency**: Ryzen 9950X (PassMark STR 4,739)
- **More specific latency**: 0.5-0.6ms
- **Lower cost**: ~$69-74/mo
- **Backup cost transparency**: $10-15/mo add-on

So after running 4 machines on ChartVPS for $260/mo, I’m migrating to 3 machines across 3 vendors:

1. **Machine 1: TradingFXVPS Aurora Bronze (~$69-74/mo with backup add-on)**

   - 4 cores Ryzen 9 9950X (PassMark STR: 4,739)
   - 8GB RAM, 50GB NVMe storage
   - 0.5-0.6ms to CME
   - **CQG infrastructure support** (critical for NT8/Continuum users - minimizes both VPS→CQG and CQG→CME hops)
   - Purpose: 25-50 fastest scalping strategies (30-sec to 2-min holds)
   - Backup: Weekly backup add-on (~$10-15/mo, factored into total cost)
2. **Machine 2: ChartVPS Alpha Mark-1 ($70/mo, backups included)**

   - 2 cores Ryzen 9 7950X (PassMark STR: 4,262)
   - 8GB DDR5, 128GB Gen4 NVMe
   - 1-2ms to CME (Downtown Chicago/Cermak area)
   - Purpose: 50 mid-speed strategies (2-5 min holds)
   - Backup: Daily snapshot included
3. **Machine 3: FXVM Advanced ($50/mo, backups included)**

   - 2 cores fast CPU
   - 4GB RAM, 90GB storage
   - 1-2ms to CME (Downtown Chicago/Cermak area)
   - Purpose: 75 slower strategies (5+ min holds, overnight)
   - Backup: Automatic daily backups included

**Total Cost: ~$189-194/mo** (vs. old setup at $260/mo = $66-71/mo savings)

**Why This Setup:**

- **Variable 1 (CPU)**: All machines have PassMark STR >4,000 ✓
- **Variable 2 (Cores)**: 2 cores on slower strategies (sufficient for 1-2 instruments), 4 cores on fastest (order flow)
- **Variable 3 (Latency)**: Testing Aurora co-location (same building as matching engine) with CQG cross-connect for fastest 25-50 strategies. Since NT8 uses CQG/Continuum, TradingFXVPS’s explicit CQG support minimizes both hops (VPS→CQG and CQG→CME). Comparing this to downtown Chicago’s 1-2ms (40 miles away).
- **Variable 4 (Backups)**: 2 out of 3 have included backups; accepting add-on cost on Aurora machine for performance testing
- **Vendor Diversity**: If one provider has an outage, only 33% of strategies go offline

**So for now, the key question I’m testing is:** Do my order flow and scalping strategies perform measurably better in Aurora with CQG cross-connect (0.5-0.6ms via TradingFXVPS, same building as matching engine AND CQG gateway) vs. Downtown Chicago (1.5ms, 40 miles from matching engine)?

Only time will tell. I’ll run parallel tests for a few months:

- Same strategies on Aurora machine (with CQG cross-connect) vs. Downtown Chicago machines
- Track: fill prices, slippage, missed fills, queue position
- Monitor whether the CQG cross-connect architecture advantage translates to better fills
- If Aurora shows no meaningful improvement → consolidate back to all Downtown Chicago and save $20-25/mo
- If Aurora shows measurable edge → consider moving more strategies there

The goal is to measure whether the architectural advantage (CQG cross-connect + same-building proximity) and 1-1.5ms latency difference (40-mile physical distance) translates to actual P&L improvement for certain specific strategy types.

## Final Thoughts

There’s no “best” VPS for automated trading. There’s only the best VPS for YOUR system profile, risk tolerance, and budget.

The four variables—CPU speed, core count, latency, and backup policy—interact in ways that force trade-offs:

- Fastest CPU + Aurora + 4+ cores + included backups = $120+/mo
- Aurora proximity = often means backup add-ons
- More cores = higher cost, but not always better for 1-2 instruments
- Cheapest price = usually means slow CPU or hidden backup costs

**The key is knowing which variables matter most for YOUR trading approach.**

For me, it’s:

1. CPU speed (non-negotiable for strategy execution)
2. Backup transparency (I’ve lost too much time rebuilding)
3. Vendor diversity (reduce single-point-of-failure risk)
4. Testing Aurora (measure actual benefit before committing)

For you, it might be completely different. And that’s the point. I hope if nothing else this gave you a few things to think about in your own search.

Am I missing something? Please let me know.

Contact: AutomatedTradingStrategies@protonmail.com.

---

💬 [2 comments](comments.md)
