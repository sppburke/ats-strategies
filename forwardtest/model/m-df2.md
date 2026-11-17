---
title: 'DF2: selection model record | ATS Research Lab'
url: https://atsforwardtest.com/model/m-df2
kind: forwardtest-model
section: Forward test
source: atsforwardtest.com (simulated forward test on live market data)
fetched_at: '2026-11-17T01:41:14Z'
---

> Saved from [atsforwardtest.com/model/m-df2](https://atsforwardtest.com/model/m-df2) on 2026-11-17. Simulated results on live market data, before commissions and slippage, as the site states.

[← Selection models](../members.md)

**These are the research notes of a trader. For educational purposes only and not meant to be investment advice.**

# DF2

Daily selection model · On the board · first scored day Sep 9 · scored here from Sep 22

Net profit, all picks (cumulative)

+$20,257

A fixed daily rule: among yesterday's losers, the two with the smallest average day.

DF2The front page, same days

| Measure | Value |
| --- | --- |
| Hit rate | 69% |
| Days up | 67% |
| Income ÷ drawdown | 1.3 |
| Max daily drawdown | $15,628 |
| Worst day | −$5,220 |
| Best day | +$11,743 |
| Days | 36 |
| Picks from | front page |

### How it chooses

Among yesterday's losers, the two with the smallest average day.

The rule and its settings are set in advance; only the data changes. Picks are declared 4:30 pm Central each weekday, using only the results up to that moment, and scored when the day is over.

### The previous day's picks Mon Nov 16 · declared in advance

The model's day: **−$554** in total, 0 of 1 picks that traded finished up. The front page, same day: **−$5,052**.

| Strategy | Result that period |
| --- | --- |
| [Strategy 130](../strategy/strategy-130.md) | did not trade |

1 more pick is not shown: it was on the front page when picked and has since been taken off. Its result is included in the totals above.

Same days: the front page

Hit rate **51%** · Days up **58%**

Income ÷ drawdown 1.2 · max daily drawdown $58,764

How it is made

Each selection model picks a few strategies before every week or day, using only the results from before that period. Fixed rules were written by hand, learners search a family of rules and re-choose the best one each period, and some models are reliability and probability methods built by an AI research agent. All of them are scored the same way, on the same periods.

Net profit is the dollars all of the model's picks made over the period shown, added up week by week, before commissions, other trading fees and slippage. Hit rate is the share of single picks that
finished up; days up is the share of days in which the model's picks together finished up. Simulated results on live market data, before commissions, other trading fees and slippage; live execution
will differ. This record was built from past days and is rebuilt until its picks have been declared ahead of time for several days. Past performance does not indicate future results.
Nothing here is investment advice. See the [FAQ](../faq.md).
