---
title: 'A5: selection model record | ATS Research Lab'
url: https://atsforwardtest.com/model/m-a5
kind: forwardtest-model
section: Forward test
source: atsforwardtest.com (simulated forward test on live market data)
fetched_at: '2026-11-17T01:41:10Z'
---

> Saved from [atsforwardtest.com/model/m-a5](https://atsforwardtest.com/model/m-a5) on 2026-11-17. Simulated results on live market data, before commissions and slippage, as the site states.

[← Selection models](../members.md)

**These are the research notes of a trader. For educational purposes only and not meant to be investment advice.**

# A5

Weekly selection model · On the board · first scored week ending Aug 21 · scored here from Aug 21

Net profit, all picks (cumulative)

+$32,337

Looks at every strategy in the forward test that has run at least 20 days, leaving out the E-mini S&P and Dow, keeps those that have won half their weeks or more, and picks the 4 with the lowest profit factor. A fixed rule found in hindsight, scored forward from the week of Oct 26.

A5The front page, same weeks

| Measure | Value |
| --- | --- |
| Hit rate | 68% |
| Weeks up | 77% |
| Income ÷ drawdown | 1.3 |
| Max weekly drawdown | $24,890 |
| Worst week | −$14,935 |
| Best week | +$26,225 |
| Weeks | 13 |
| Picks from | all strategies |

### How it chooses

Looks at every strategy in the forward test that has run at least 20 days, leaving out the E-mini S&P and Dow, keeps those that have won half their weeks or more, and picks the 4 with the lowest profit factor. A fixed rule found in hindsight, scored forward from the week of Oct 26.

The rule and its settings are set in advance; only the data changes. Picks are declared Friday at 4:30 pm Central, using only the results up to that moment, and scored when the week is over.

### Last week's picks week ending Nov 13 · declared in advance

The model's week: **+$5,350** in total, 3 of 3 picks that traded finished up. The front page, same week: **+$28,419**.

| Strategy | Result that period |
| --- | --- |
| [Strategy 240](../strategy/strategy-240.md) | **+$2,020** won |

3 more picks are not shown: they are not on the front page. Some models choose from every strategy in the forward test, not only the front page, and this page names only front-page strategies. Their results are included in the totals above.

Same weeks: the front page

Hit rate **55%** · Weeks up **69%**

Income ÷ drawdown -0.2 · max weekly drawdown $168,498

How it is made

Each selection model picks a few strategies before every week or day, using only the results from before that period. Fixed rules were written by hand, learners search a family of rules and re-choose the best one each period, and some models are reliability and probability methods built by an AI research agent. All of them are scored the same way, on the same periods.

Net profit is the dollars all of the model's picks made over the period shown, added up week by week, before commissions, other trading fees and slippage. Hit rate is the share of single picks that
finished up; weeks up is the share of weeks in which the model's picks together finished up. Simulated results on live market data, before commissions, other trading fees and slippage; live execution
will differ. This record was built from past weeks and is rebuilt until its picks have been declared ahead of time for several weeks. Past performance does not indicate future results.
Nothing here is investment advice. See the [FAQ](../faq.md).
