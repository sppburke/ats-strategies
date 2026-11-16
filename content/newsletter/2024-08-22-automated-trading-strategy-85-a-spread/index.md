---
title: 'Automated Trading Strategy #85: A Spread Strategy Created With The Help of LLMs'
date: '2024-08-22'
updated: '2024-08-22'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-85-a-spread
slug: automated-trading-strategy-85-a-spread
post_id: 147679211
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Strategy 40_rev
- Strategy 40 reverse
- Strategy 40
strategies:
- '85'
wordcount: 1799
comments: 9
reactions: 0
description: These are exciting times...
cover_image: images/97ed4e1d-113e-4f3f-86ad-5682335f19fe_300x168.jpg
downloads:
- file: downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER LICENSE AGREEMENT (EULA) .pdf
  source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing
- file: downloads/gdrive/strategy85__1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/Strategy85.zip
  source: https://drive.google.com/file/d/1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/view?usp=sharing
---

# Automated Trading Strategy #85: A Spread Strategy Created With The Help of LLMs

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-85-a-spread) · 2024-08-22 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. If you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. **The best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This material is for educational purposes only and should not be viewed as investment advice.*

---

### These Are Exciting Times

When I first started ATS, it was out of boredom and bit of grief. I got together with two other traders during COVID lockdowns and we hammered out a few strategies. While we had no confidence in our programming ability, Ninjatrader filled the gap. To be clear, what attracted NT8 to me and so many other retail traders is that it **did not require the need to learn programming.**

That was four years ago. Little did I know that in 2024 I would have access to a suite of tools that would allow me to create automated strategies using human language. LLMs have given us the ability to create trade structures that “non-coders” could never do with the Strategy Builder or even with a programmer.

![](images/50b998a5-b435-4799-8c31-2ae64940d430_400x166.gif)

This is truly a golden age for traders. Every day another model is introduced (Devin, Aider, Cursor) that does something better. I am particularly interested in an academic application called [Sakana](https://sakana.ai/ai-scientist/) that allows LLMs to conduct scientific research. But getting back to what LLMs can do for trading, a subscriber recently asked about a spread strategy that I discussed about a year ago (thanks for the nudge Cora). At the time, I was told the strategy **could not be done**.

It took a few days, but I figured out how to do it. These are the backtest results for the spread strategy created with the help of two LLMs and NT8:

![](images/9a2b1682-09da-4efe-9ca2-c86cc18d41f5_3324x586.png)

*Backtest period: 6/30/24 to 8/20/24*

These are promising results, especially given the time period. *Due to the nature of the strategy, the performance data above is only for the dates: **6-30-24 to 8-20-24.***

Now let’s review how I created Strategy 85.

### How To Use LLMs To Create Automated Trading Strategies For NT8

<!-- paywall-break: everything below was behind the subscriber paywall -->

The following is a quick tutorial on how to use LLMs to create strategies for use on NT8, but I’m sure the basic process can apply to most platforms. We’re going to create a strategy I’ve been wanting to create for a while — a micro/mini spread strategy.

I started this process using [ChatGPT 4o](https://chatgpt.com/). It works until it doesn’t, and I have no doubt that ChatGPT 5 will be better, so I keep checking back, but for now, it takes two to three times longer to create a strategy with ChatGPT4o over [Claude](https://claude.ai). This space changes rapidly, but these are the two LLMs I use for now. When I first started with ChatGPT4o, it took approximately 20 iterations to get the strategy right. Then I took it to Claude and it takes about eight iterations. Here’s the process:

1. For NT8, you want to open the **Ninjascript Editor** and an **Ninjascript Output** window. These options are available after clicking on the “***New”*** drop-down window in the Task bar.
2. Pull up the LLM-- I like Claude, but you can try this framework out on any LLM.
3. Ask the LLM to create a strategy for you that you can use for NT8. For example, “Please create a spread strategy for me that I can use in NT8.'“ You may want to specify the time frame, market regime, instruments (domains) to use, etc. The more you do, the better your prompt will be. I like to add debugging instructions, but it will prompt you to do this if you need it.
4. The LLM will give you code. Copy the code.
5. Go to the Ninjascript Editor. Create a new Strategy and delete the contents of the template provided. Paste the code provided by the LLM into the Ninjascript editor.
6. Compile the code.
7. If it works, you’ll have a new strategy. Look for the strategy in the Strategy Analyzer to run. If it doesn’t, you’ll receive error codes at the bottom of the editor.
8. Clip or cut and paste these error codes into Claude. Step 8 is an iterative process. You can clip an image of errors and paste that image into Claude. It will tell you what the errors are and give you new code to enter.
9. You may need to repeat this process for a third, fourth, fifth, sixth or even eleventh time. The more complicated the strategy, the longer it will take. If you bump into a big road block, you can try feeding the code into another LLM.
10. Add additional parameters, commands or indicators if desired.

As an alternative, you might also try asking the LLM, “Can you help me to create a strategy in NT8 in 5 to 10 steps?” It may even provide better instructions than the list above.

Once the strategy complies, run it on the Strategy Analyzer to see how it performs. I like using the Genetic model first (“keep best results” should be higher than 30 in Settings) to test a wide range of variables. Then I cut and paste those results into Claude and ask for any patterns that might help to narrow down permutations for brute force optimization. Here’s an example of the prompt:

`I’d like to optimize using brute force but I need to reduce the parameter settings for fewer permutations. Do you have any suggestions on what those settings should be? I’d like to base it on the patterns observed in the following performance chart.`

Then I included the performance chart in the prompt window.

This was the response from Claude:

`For the brute force optimization, you might structure your parameters like this:`

- `Entry Spread: 10 to 120, step 10`
- `Exit Spread: 10 to 70, step 5`
- `Period: 5 to 100, step 5`

`This would give you 12 x 13 x 20 = 3,120 combinations, which should be manageable for most systems to brute force optimize.`

I’ve done this enough times to know that **the suggestions are sound**. You have to think of LLMs like a new hire associate fresh out of B school—check all work until confidence builds over certain tasks. When it comes to pattern recognition on an image or several images (charts, tables, etc), Claude and ChatGPT4o are masterful.

You can also use “Projects” to add a group of files for Claude. This feature was just added a few days ago for me, so it’s new, but I’m looking forward to the functionality.

If you’re looking to take this one step further, try asking Claude to help you build a strategy using [Google's colab](https://colab.research.google.com/). It’s pretty quick to learn and you have more flexibility to work with Python and its tool-sets. It also has the ability to act as agent that can access multiple applications. You don’t have to know Python to do this, but it does take some patience.

That’s it. Of course you’re going to run into some roadblocks, but you just have to take a break and come back to it later. Keep pushing through. The quest has become a race and I think LLMs give traders a huge advantage.

### Strategy 85: Strategy Structure & Key Attributes

This strategy implements a spread trading approach between the NQ (Nasdaq-100 futures) and MNQ (Micro Nasdaq-100 futures) contracts. The goal of a spread strategy is to profit from a temporary divergence in price between two instruments. The goal of this micro / mini spread strategy is to profit from the temporary divergence between the full-sized NQ contract and its micro (MNQ) counterpart, assuming these divergences will eventually converge. Here's a breakdown of what the strategy is doing:

It defines two main parameters to use as variables:

- EntrySpreadThreshold: The spread level at which to enter a trade.
- ExitSpreadThreshold: The spread level at which to exit a trade.

The strategy is set to `Calculate.OnEachTick` for the most responsive trading.

Spread is calculated by looking at the current spread between NQ and MNQ:

**Spread = (NQ price * 20) - (MNQ price * 2 * 10)**

If the spread is greater than EntrySpreadThreshold, it goes short NQ and long MNQ. If the spread is less than -EntrySpreadThreshold, it goes long NQ and short MNQ.

It exits the position when:

- For short positions: the spread falls below ExitSpreadThreshold
- For long positions: the spread rises above -ExitSpreadThreshold

Note, the strategy only enters a position when the market is flat and uses a 1:10 ratio between NQ and MNQ contracts.

When setting the strategy, **be sure to update the MNQ contract to** **the most current contract month** if not done so already.

### Next Steps and Future Research

There’s a lot that can be done with the basic structure of this strategy. In particular, I’ll be:

- conducting co-integration and autocorrelation studies among independent or non-derivative asset pairs and using the pairs with the best scores in the strategy instead of MNQ and NQ.
- using the same structure to create a hedge strategy based on an optimized mini/micro ratio. If you’ve used a spread trade strategy to hedge before, you know the potential here, especially from a portfolio perspective. Currently, the strategy uses a 1:10 ratio between NQ and MNQ contracts to keep the dollar value exposure similar. I think the real fun starts when we start optimizing on this ratio using entry/exit commands.

The hunt continues…

I’ll be including Strategy 85 in the forward test. Look for an update on the forward test at the end of the week.

Please let me know if you have any question/comments/suggestions.

Contact: AutomatedTradingStrategies@protonmail.com

---

### Download Strategy 85 for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the [end user agreement](../../../downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER%20LICENSE%20AGREEMENT%20%28EULA%29%20.pdf "source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing").

#### *****NOTE: Depending on how the strategy downloads, it will be listed in the Strategy Analyzer as either Strategy 85v3 or MnqNqSpreadStrategyFinal. My apologies for the confusion.**

### Click [here](../../../downloads/gdrive/strategy85__1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/Strategy85.zip "source: https://drive.google.com/file/d/1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/view?usp=sharing") to download Strategy 85

Download the Strategy to your desktop, keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On

Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).

---

💬 [9 comments](comments.md)
