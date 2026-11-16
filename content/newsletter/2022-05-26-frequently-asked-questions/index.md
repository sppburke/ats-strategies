---
title: 'Automated Trading Strategies: Frequently Asked Questions'
subtitle: '...And a Few You Didn’t Think To Ask'
date: '2022-05-26'
updated: '2026-10-26'
url: https://automatedtradingstrategies.substack.com/p/frequently-asked-questions
slug: frequently-asked-questions
post_id: 56230674
type: newsletter
section: Newsletter
audience: everyone
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 1864
comments: 12
reactions: 7
description: Answers to Some FAQs
cover_image: images/1dccc5e0-ec82-499b-882d-ae576bb1de33_700x350.jpg
---

# Automated Trading Strategies: Frequently Asked Questions

*...And a Few You Didn’t Think To Ask*

> [Original post](https://automatedtradingstrategies.substack.com/p/frequently-asked-questions) · 2022-05-26 · Newsletter · free

**ATS Frequently Asked Questions**

**A Quick Note Before You Subscribe**

Strategy files are digital goods, and once they’re downloaded they can’t be returned. For that reason, refunds aren’t issued after any file has been accessed. Please read through these FAQs before you download anything.

**1. Who Is This For?**

If you’re a trader, quant, portfolio manager, math or physics enthusiast, or simply curious about the inner workings of automated trading strategies, this is for you.

You don’t need coding skills, just curiosity and the willingness to experiment. My readers range from 20-year veterans to brand-new traders who want to understand how real strategies are developed, tested, and refined.

**2. What Makes ATS Different?**

Most trading content is either hype or generic. I’ve been trading for 20+ years and publishing ATS since January 2021. Every strategy runs in a live forward test, and the full record sits on atsforwardtest.com for anyone to check, wins and losses alike.

**3. Do You Guarantee Profits?**

No. Markets change, and no strategy works forever. What I do guarantee is real strategies and a real forward test record, so you can decide what’s worth running in your own simulated accounts.

**4. Where Can I Find ATS Strategies?**

Here’s a list of all ATS Strategies as published on Substack: [Strategy List](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md). This does not include all strategies in the forward test on atsforwardtest.com. Some require a license. They run in NinjaTrader 8 like any other strategy for as long as your subscription is active.

**5. Do I Get the Source Code?**

For select strategies, yes. Most of the earlier strategies share the full code, however, more recent strategies require a license.

**6. What Is Your Refund Policy?**

Strategy files are digital goods, and once they’re downloaded they can’t be returned. For that reason, refunds aren’t issued after any file has been accessed.

**7. What’s the First Thing I Should Do Once I Sign Up?**

- Read the FAQs (you’re doing that now).
- Review the Strategy Description page (https://automatedtradingstrategies.substack.com/p/ats-strategies).
- Check the live record on atsforwardtest.com.
- Pick a strategy and start your own forward test using live data on a simulated account.

You don’t have to copy my exact process. I started with just 10 strategies and grew from there. The first quarter is the hardest, and it gets easier as you go.

**8. How Do I Start My Own Forward Test?**

One thing that sets ATS apart from other newsletters is that I test every strategy on live data. The account is simulated, the data is real-time.

You can use multiple Sim101 accounts for forward testing, all connected to a simulation data feed. You can read more about forward test updates in the Mudder Report, and subscribers can access a step-by-step tutorial here: Forward Test Update (April 11, 2024) (https://automatedtradingstrategies.substack.com/p/forward-test-update).

**9. Which Strategies Are the Best?**

Check the front page of atsforwardtest.com. It shows a showcase of the best performing strategies. Paid subscribers also get the selection-model board in ATS Research, updated hourly.

**10. Are Your Strategies Compatible With NT7?**

No. NinjaTrader 8 indicators and strategies are not necessarily compatible with NinjaTrader 7.

**11. What If the Strategy Isn’t Working?**

If you have trouble duplicating backtest results, try the following:

- Clear the cache. Shut down NinjaTrader, go to the Documents\NinjaTrader 8\db\ directory, and rename or move the cache, day, minute, and tick folders. Relaunch NinjaTrader, connect only to your NinjaTrader connection, and run the backtests. (https://ninjatrader.com/support/forum/forum/ninjatrader-8/strategy-development/1203593-backtest-results-very-inconsistent-retesting-same-variables-different-results)
- Use the same session template: CME US Index Futures ETH in Trading Hours. (https://ninjatrader.com/support/forum/forum/ninjatrader-7/platform-technical-support/89018-different-results-for-backtests-with-same-parameters)
- Use the US date format: Month-Day-Year.
- If the strategy has embedded data series, update to the current front month. Tutorial here: How To Update A Strategy To The Current Front Month In NT8 Using The Strategy Builder (https://automatedtradingstrategies.substack.com/p/update-strategy-front-month).

If you’re still having trouble, email me at AutomatedTradingStrategies@protonmail.com with an inline screenshot of your strategy analyzer results.

**12. Why Do You Only Provide 1-Year Backtests?**

Short answer: I don’t trust backtests.

Long answer: historical data quality declines the further back you go, and even when results look better in the past, I can’t rely on them. Standard backtests use historical data that’s inherently flawed, and long-dated backtests make that worse.

I value recent performance over older performance because it’s more relevant to current market rhythms. Focusing on recent intraday data, like the last 60 days, keeps strategies tuned to current conditions while minimizing overfitting risk. Markov state analysis supports this approach, since it weights the most recent states higher when working with large data sets.

**13. Do Your Strategies Work on Cryptocurrencies?**

Some do. Strategies 24 and 26 showed promise with crypto, and I’m testing BTC futures on several strategies in the ATS Forward Test.

**14. What Is Overfitting and How Do You Handle It?**

Overfitting happens when a strategy is too closely tailored to past data, which makes it weak in live markets.

I’ve written about it in detail here: Overfitting:

- What Is It and What Can We Do About It? (https://automatedtradingstrategies.substack.com/p/overfitting) and
- What Are We Doing to Ensure Backtest Accuracy? (https://automatedtradingstrategies.substack.com/p/backtest-accuracy).

The best way to avoid overfitting is to find the right conditions for the regime, not the entire data set. Use backtests as a guidepost, then forward test on live data using multiple variations of the strategy.

**15. What’s the Difference Between AI and Normal Strategies?**

AI Strategies are created with the help of generative AI (for example, AI Strategy 4 and AI Strategy 9). All other strategies are built by ATS directly (for example, Strategy 3 and Strategy 4).

AI Strategy 6 is not the same as Strategy 6. You’ll find a list of all AI strategies at the bottom of the Strategy Description page.

**16. Why Are Your Strategies Too Simple or Too Complex?**

Some say they’re too complex, others say not complex enough. The aim is consistent performance, not complexity.

If you have questions about a strategy, reach out. I respond to every email and comment.

**17. Why Give Away Free Strategies?**

Strategies 1 and 5 are free because they’re teaching tools that show you the process. Free doesn’t mean weak.

**18. Are Markets Rigged?**

Not in the way most people think. Retail traders have worked under “unfair” conditions for years. The best play is to identify and use the traps set by bigger players. Read: Is the Market Rigged for Retail Traders? (https://automatedtradingstrategies.substack.com/p/rigged-market).

**19. Why Use Profit Factor Instead of Payoff Ratio?**

I use profit factor to measure the strength of ATS strategies because it tells us immediately whether the strategy was profitable in aggregate:

- Profit Factor = Gross Profit ÷ Gross Loss
- Payoff Ratio = Average Winner ÷ Average Loser

The payoff ratio tells you about the average trade, while profit factor tells you about the total strategy. To know whether a payoff ratio strategy is profitable, you wouild still need to multiply it by the win rate.

For example:

- Payoff ratio of 0.92 with a 63% win rate: losing per trade on average, with a win rate high enough to be profitable overall.
- Payoff ratio of 11.36 with a 12% win rate: huge winners, a low win rate, and profitability that depends on frequency.

The holy grail would be a payoff ratio like 11.36 with a win rate of 63%.

**20. How Can I Learn to Create Automated Strategies?**

Start with the free daily training NinjaTrader provides. They offer sessions on platform basics, strategy building, and advanced topics. I’m not affiliated with NinjaTrader. Their official training and documentation are simply the best place to begin.

**21. Which Strategy Is Best for a $10K Account?**

There’s no single strategy for a $10K account. Here’s the process I use:

- Pick 5+ strategies based on profit factor, either ATS strategies or your own.
- Run each in live simulation on a VPS for at least 3 months.
- Fund a simulated account with the max historical drawdown plus a buffer for each strategy that performs within your risk tolerance.
- Compare live performance to backtest results.
- If results align, try it live on a micro contract, and be prepared for full account loss.

**22. Do Your Strategies Work With Renko?**

Yes and no. Renko works well in the backtest, though it’s an abstraction because the NT8 backtest engine has a hard time with the Renko calculation. The best way to try Renko is to run a forward test. Renko strategies work particularly well in trending markets.

**23. What Is Slippage?**

Slippage is when you receive a different fill price than expected, or miss trades entirely. Contrary to popular belief, it can be positive or negative.

To minimize slippage:

- Use limit orders instead of market orders.
- Trade contracts with higher volume per tick.
- Avoid illiquid or overly volatile conditions.

**24. How Do You Spot Choppy Sessions?**

Choppy sessions often have long tails on candles. Think of surfing: in rough, choppy waves, the best movement is short, controlled back-and-forth motion.

In market terms, that means strategies with shorter targets, longer stops, and limit orders during these periods. The challenge is building an algorithm to detect chop in real time, which is why I’m studying Hidden Markov Models to identify regime changes.

**25. What’s Your Favorite Platform?**

My two favorites are NinjaTrader 8 and QuantConnect.

**26. What’s Your Favorite Platform?**

My two favorites are NinjaTrader 8 and QuantConnect.

**27. What Can Market Physics Teach Us?**

Markets are driven by auction mechanics. Price isn’t random, and an auction framework explains patterns, momentum, and reversals.

Full discussions:

- What Can Auction Mechanics and Market Structure Tell Us About Trade Strategy? (https://automatedtradingstrategies.substack.com/p/auction-mechanics)
- From Codebreaking to Market Mastery (https://automatedtradingstrategies.substack.com/p/from-codebreaking-to-market-mastery)

**28. Which Futures Contracts Should I Use?**

It depends on your trading style and objectives. I start with NQ in the forward test. If NQ is successful, I create additional variations using other instruments, data series, and time frames.

**29. Is This a Good Time to Invest?**

There’s never a perfect time. Think of it like surfing: the best waves often come in the middle of the storm. If you wait for calm seas, you’ll miss the opportunity entirely.

**Final Word**

I’ve been hunting for the holy grail of automated trading strategies for over two decades. Since 2021, I’ve documented every step here, the wins, the losses, and the lessons, so you don’t have to start from scratch.

If you’ve read this far, you’re not just curious. You’re the kind of trader who values process over hype, and that’s exactly who I built ATS for.

Paid subscribers get:

- Leased builds and source code for select strategies
- Free access to ATS Research on atsforwardtest.com.
- Strategy breakdowns, logic, and intended market conditions.
- Member-only posts on market structure, psychology, and anomalies.

If you’re ready to get serious about forward testing, upgrade now and start your own forward test today.

---

💬 [12 comments](comments.md)
