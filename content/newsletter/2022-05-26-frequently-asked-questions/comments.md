---
title: 'Comments on: Automated Trading Strategies: Frequently Asked Questions'
post: index.md
post_title: 'Automated Trading Strategies: Frequently Asked Questions'
url: https://automatedtradingstrategies.substack.com/p/frequently-asked-questions/comments
slug: frequently-asked-questions
date: '2022-05-26'
section: Newsletter
kind: comments
comment_count: 12
---

# Comments — Automated Trading Strategies: Frequently Asked Questions

**Damian** · 2022-08-25 · ♥ 1

What’s your favourite VPS service provider? What to look for when choosing one?

> **Celan Bryant (CB)** *(author)* · 2022-10-10
>
> Hi Damian, I thought I answered this already. My apologies for the delay.
>
> The best VPS by definition is the one that never goes offline. So downtime is the most important selling point and it's what most vendors reference in terms of capabilities. That said, in my experience, the best provider is one that responds back to you within 5 minutes. That's my personal test. Hope that helps.
>
> Trade well,
> Celan

---

**Oliver Sumpton** · 2022-09-28 · ♥ 1

An article referenced under the question, "What is overfitting and what are you doing about it?," is locked behind a paywall. Does this article, "How Can You Tell If An Automated Trading Strategy Will Perform Well Over Time?," explain how Ninjatrader's Walk Forward optimization method is leveraged in ATS development?

Assuming some type of walk forward analysis is utilized, why compare the backtest results of strategies instead of the combined OOS walk forward series for each strategy?

> **Celan Bryant (CB)** *(author)* · 2022-09-29
>
> Hi Oliver,
>
> Thank you for the question/suggestion. We've had a lot of difficulty with backtest accuracy so at the beginning of September, I started a real-time test on a virtual server to compare to backtest results. Those results are shared every week in the Mudder Report.
>
> Also, as a quick note, we don't optimize on indicator parameters -- it leads to overfitting. However, just recently, I started using NT8s walk-forward optimization analysis to test optimization strategies based on time series. I got some great results, but then we still have the issue of accuracy with real-time data. It always seems to come back to that.
>
> In your research, have you found the walk-forward optimization to be more accurate than the backtest? How are you using it? Have you found any success with any of the other tools available in the Strategy Analyzer?
>
> Thanks,
> Celan

---

**Bob McRae** · 2022-10-09 · ♥ 1

I'm sorry if I missed something obvious, but I cannot see anywhere I've looked -- including the source code of your strat #1 -- are your strategies applied to a single security, or a pool?  Could you please either point me to the description of how the strategies are applied to the asset(s)?

Secondly, while back-testing is a reasonable tool, what I would LOVE to see is how the strategies worked when applied to a validation or -- better -- a test period.  While I am relatively new to the data science world, I have come to understand that performance degrades from training to validation to test -- depending on the strength of an algorithm.

Lastly, I think it would be appropriate to report on percentage of gains vs absolute dollar amounts.  I don't know what the basis is; so how can I assess the net gain performance?

Thanks in advance.

> **Celan Bryant (CB)** *(author)* · 2022-10-10
>
> Hi Bob,
>
> There's a lot of info I know, so I'm going to point you to two places:
>
> 1) https://automatedtradingstrategies.substack.com/p/strategy-descriptions
>
> 2) https://automatedtradingstrategies.substack.com/p/automated-trading-strategies-september-5fb
>
> The first link is the most recent performance chart that gets updated every two months. The second link is to our most recent update.
>
> We are concentrated on futures contracts now, but hope to branch out to other assets in 6 months or so.
>
> Most strategies are based on running a single asset, however, we've just started testing portfolios as well. You can read about how that's going in the most recent Mudder Report:
>
> https://automatedtradingstrategies.substack.com/p/the-mudder-report-20-100222-100722
>
> You are right about performance degradation. It is something we talk about a lot in updates. Backtest accuracy has plagued us religiously, but we've figured out a way to carve out about 85% of the associated risk in development. Again, all of this is documented in the updates.
>
> The metrics we use to monitor performance have been a work-in-process and are very different from when we first started. You can scroll to the bottom of either link above -- (1) or (2) -- for metric definitions. For example, we use profit factor now (gross profit/gross loss) as our primary attribute. I also give you the gross profit and gross loss, along with the drawdown, so you can get a better feel for how the strategy works. I also give you the percentage of profitable trades, max/min daily low/high, max/min cumulative low/high and various per trade stats. Take a look at the most recent performance chart in (1) above.
>
> Hope that helps. Let me know if you still have any questions.
>
> Celan

---

**Bob McRae** · 2022-10-13

Thanks for the response Celan.  I read the Strategy Descriptions page, the September update, and the Mudder Report.  I also did a bit of research on performance metrics.  I see the merit (and simplicity) of the Profit Factor, but I still think performance metrics should: (1) be reported as a percent of the investment,  (2) be reported on an annualized basis, and (3) be compared to the underlying asset.

On point #1: I am still unclear what the basis (investment) was when reporting a $2.7MM net profit in the September Update.  How can I put that into context with any other investments?  In order to make investment decision, one must be able to compare performance across different vehicles.  Right?

Point #2: without understanding the investment period, we cannot compare across different vehicles.

Point #3: Compared to buy & hold, strategies are complicated and can be riskier.  As a result, the best comparison of both performance and risk is against the buy & hold of the underlying asset.  No?

I hope you take these perspectives into considering as you continue to develop your system.

---

**Celan Bryant (CB)** *(author)* · 2022-10-13

Hello again Bob,

Thanks for your response. I appreciate the questions.

I understand you are looking for a measure of return based on percentage of investment. We use return on max drawdown as a proxy. It is the 5th column in the performance chart. The date of the performance chart is one year (the exact dates are highlighted in yellow). It is assumed that all accounts start at $0, though in reality you would need a minimum account balance to get started. This is why we suggest a starting account value of max drawdown plus a small buffer for margin. See below for metric definitions.

I also noticed that the total/average column that is usually at the top of each portfolio update was omitted in September. I think that might be part of the issue here too as you reference $2.7MM in net profit. So, I've made that correction. If you go to the update now, you will find the total/average rows at the top of the portfolio. You will also find a total portfolio return on max drawdown, which is 633%. This is based on a total portfolio max drawdown of $418K. Also, keep in mind that these are all backtested numbers. We're currently working on duplicating these results using real-time data.

Thanks again for the feedback. Let me know if you're looking for something more.

Celan

Drawdown - This refers to the maximum drawdown statistic, which provides you with information regarding the biggest decrease (drawdown) in account size experienced by the strategy. Drawdown is often used as an indicator of risk.

Drawdown = single largest Drawdown

As an example, your account rises from $25,000 to $50,000. It then subsequently drops to $40,000 but rises again to $60,000. The drawdown in this case would be $10,000 or -20%. Take note that drawdown does not necessarily have to correspond with a loss in your original account principal.

Return on Max Drawdown - We’ve added a dollar value for max drawdown along with a measure of return (return on max drawdown), which is calculated by dividing net profit by the max drawdown. In this way, max drawdown is considered the max capital investment. You can use the dollar value of max drawdown as a proxy for how much capital you need to trade the strategy. And, the higher the return on max drawdown, the better the strategy is in terms of risk/reward.

---

**matthew** · 2025-03-27

If I sign up for the monthly subscription and I need to cancel for any reason before the second month, do I get charged for a second month?  Thank you.

> **Celan Bryant (CB)** *(author)* · 2025-03-27
>
> Hi Matthew, I asked Substack Support (substack.com/support) your question and this was the response, "Based on our subscription system, if you cancel your monthly subscription before the renewal date, you won't be charged for the next billing cycle. You'll receive an email reminder about a week before your subscription is set to renew, giving you time to cancel if needed. Once cancelled, your subscription will remain active until the end of the current billing period, after which you'll automatically become a free subscriber without any additional charges." I hope that helps. Best, Celan

---

**matthew** · 2025-03-28

Thank you Celan.  I signed up last night.  Your service and articles are great.  I am just starting to get into automation. I started going over several articles and researching the strategies I want to try first.  I was wondering if you could give me some advice.  I am a full time professional and dad so I don't have a lot of time and I want to be as efficient as I can.  I am looking for some automated strategies that I can use on prop firm accounts.  This means I need fairly low drawdown with consistent profit.  Which strategies do you recommend I test first?  I was planning on starting with 56 55 57 63 67 and 9.  Also I was wondering about strategies 9 and 15.  I noticed they are unpublished.  I read your article about how you are changing to ATR and the pricing structure is $49 per month and you will be removing all strategies soon.  Are you still planning that?  I am sorry you had a bad experience with people selling your code.  Is there a best strategy that you recommend that is not published that I could purchase?  Any guidance you provide would be appreciated.

> **Celan Bryant (CB)** *(author)* · 2025-03-28
>
> Thanks for the kind words, I'm glad you like the content. As for my recommendation on prop accounts, that's a hard one. I've written a few posts regarding evaluation accounts (https://automatedtradingstrategies.substack.com/p/how-to-be-a-funded-trader?utm_source=publication-search) so you might want to start there. I do plan on writing an update to that article at some point this year. If the strategy is unpublished it means it is not available with the subscription. I will likely remove more strategies at the end of Q2, but will notify all subscribers well in advance. Im not sure what you were reading. ATS Research used to be lower price newsletter, but that was subsumed into ATS quite some time ago. I am not selling any strategies outside of the subscription yet, though that is in the horizon and subscribers will be the first to know. My advice is to set up a forward test as soon as possible.  Many of your questions will be answered through that process. The more strategies/variations you can run, the better. Hope that helps. Let me know if you have any other questions.
