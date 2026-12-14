---
title: 'D3: selection model record | ATS Research Lab'
url: https://atsforwardtest.com/model/m-d3
kind: forwardtest-model
section: Forward test
source: atsforwardtest.com (simulated forward test on live market data)
fetched_at: '2026-12-10T16:01:27Z'
---

> Saved from [atsforwardtest.com/model/m-d3](https://atsforwardtest.com/model/m-d3) on 2026-12-10. Simulated results on live market data, before commissions and slippage, as the site states.

[← Selection models](../members.md)

**These are the research notes of a trader. For educational purposes only and not meant to be investment advice.**

# D3

Daily selection model · On the board · first scored day Sep 22 · scored here from Sep 22

Net profit, all picks (cumulative)

$16,342

A daily selector: each day it follows whichever daily model has the best hit rate so far.

D3The front page, same days

| Measure | Value |
| --- | --- |
| Hit rate | 58% |
| Days up | 56% |
| Income ÷ drawdown | 1.0 |
| Max daily drawdown | $16,492 |
| Worst day | −$5,220 |
| Best day | $11,743 |
| Days | 50 |
| Picks from | front page |

### How it chooses

Each day it follows whichever daily model has the best hit rate so far.

The rule and its settings are set in advance; only the data changes. Picks are declared 4:30 pm Central each weekday, using only the results up to that moment, and scored when the day is over.

### The previous day's picks Wed Dec 9 · declared in advance

The model's day: **$435** in total, 1 of 2 picks that traded finished up. The front page, same day: **−$6,494**.

| Strategy | Result that period |
| --- | --- |
| [Strategy 5 Enhanced](../strategy/strategy-5-enhanced.md) | **−$420** lost |
| [Strategy 206](../strategy/strategy-206.md) | **$855** won |

Same days: the front page

Hit rate **50%** · Days up **52%**

Income ÷ drawdown -0.2 · max daily drawdown $98,212

How it is made

Each selection model picks a few strategies before every week or day, using only the results from before that period. Fixed rules were written by hand, learners search a family of rules and re-choose the best one each period, and some models are reliability and probability methods built by an AI research agent. All of them are scored the same way, on the same periods.

Net profit is the dollars all of the model's picks made over the period shown, added up week by week, before commissions, other trading fees and slippage. Hit rate is the share of single picks that
finished up; days up is the share of days in which the model's picks together finished up. Simulated results on live market data, before commissions, other trading fees and slippage; live execution
will differ. This record was built from past days and is rebuilt until its picks have been declared ahead of time for several days. Past performance does not indicate future results.
Nothing here is investment advice. See the [FAQ](../faq.md).
