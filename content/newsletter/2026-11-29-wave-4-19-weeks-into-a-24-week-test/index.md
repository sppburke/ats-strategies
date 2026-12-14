---
title: 'Wave 4, 19 Weeks Into a 24-Week Test: The Selection Model Crumbles, and Bernie Bernoulli Becomes the APM to Beat'
subtitle: The Selected Book Down $79,371 in Two Weeks, the Bench Up $22,812, and One Manager Still in the Green
date: '2026-11-29'
updated: '2026-11-29'
url: https://automatedtradingstrategies.substack.com/p/wave-4-19-weeks-into-a-24-week-test
slug: wave-4-19-weeks-into-a-24-week-test
post_id: 226933705
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
tags:
- Selection models
- Wave 4
- Intermittent Portfolio
- APMs
wordcount: 2836
comments: 0
reactions: 2
description: The Selected Book Down $79,371 in Two Weeks, the Bench Up $22,812, and One Manager Still in the Green
cover_image: images/5c300397-1f57-4636-9742-7856f0464b74_1203x677.png
---

# Wave 4, 19 Weeks Into a 24-Week Test: The Selection Model Crumbles, and Bernie Bernoulli Becomes the APM to Beat

*The Selected Book Down $79,371 in Two Weeks, the Bench Up $22,812, and One Manager Still in the Green*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-4-19-weeks-into-a-24-week-test) · 2026-11-29 · Newsletter · paid subscribers

![](images/4d9b9bf0-28d1-44f0-892d-51d9d0452b54_1323x561.png)

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

> “Fire tests gold, misfortune brave men.”
>
> Seneca, On Providence

The Wave 4 Selection Model started out great, like all things trading, and then crumbled.

The last weekly update went out November 15. Last weekend’s post covered the selection models, so this one covers two weeks of Wave 4, and they were the two most violent weeks the test has seen.

**The week of November 16th** the Nasdaq dropped 10%, its largest one-week loss since March 2020, and closed that Friday down 5.3% on the day. The Selected Book, the fifteen strategies the model picked for the week, lost $65,558 and was red four of five days. The bench lost $21,923. The Full Roster lost $87,481, the worst week of the test.

**The week of November 23rd** the Nasdaq came back 6.7%, its biggest weekly gain since April. The Full Roster made $30,922, its second best week of the test. The Selected Book lost $13,813 while the bench made $44,735. The result is risible: the strategies the model benched beat the ones it picked by $58,548 in a single week.

Here is where everything stands, since selection went live on November 2:

![](images/d5eae605-a45c-4074-a1b7-f0f6e8433a38_1312x612.png)

Through all of this only one automated portfolio manager is green: Bernie Bernoulli.

![](images/673c9317-8bf0-4b54-99d7-11d03baa46da_1203x481.png)

Bernie didn’t go to the moon, but he did manage to stay positive during one of the worst periods of the test. To put a finer point on it, Bernie was given access to the same trades as all other APMs and somehow turned a loss (in every possible way), into a $55K gain. And while I would have preferred for The Selected Book and APM Lineup to have performed better, juxtaposed against their cumulative losses, Bernie’s performance is only more impressive.

#### Where Do the Single Strategies Stand?

Nineteen weeks in, The Selected Book and APM Lineup re down, but the top ten single strategies are up $169K with a 1.22 profit factor on a $54K drawdown. Strategy 3 still leads, with the lead cut from $40K to $17K. Strategy 132 moved up to second at $29,140, and Strategy 108v2 is third, $200 back.

Here’s the top 10 over the full nineteen weeks:

![](images/a8f56e6c-a50a-4a66-8386-7f50dedd615e_1987x888.png)

#### How Did the APMs Do?

The lineup lost $179,340 the week of November 16 and $101,638 the week of November 23. Friday the 20th alone cost the seven managers $150,655. Every manager that copied Strategy 3 through that week carried the loss. Here’s an updated Trading Derby:

![](images/5c300397-1f57-4636-9742-7856f0464b74_1203x677.png)

There’s no change to the lineup this week. All seven managers stay on for November 30.

It’s important to keep this in proportion. The Selected Book has traded four weeks, and one week did most of the damage. I’m going to keep monitoring the Selected Book, the Full Roster and the Bench. What we’re on the hunt for is a better selection model and a full roster of uncorrelated strategies.

**The hunt for a better selection model starts with a closer look at Bernie Bernoulli.**

Bernie is built on a Hidden Markov Model (HMM), the math I first wrote about in [From Codebreaking to Market Mastery](../../ats-research/2025-08-06-from-codebreaking-to-market-mastery/index.md). An HMM assumes the market has hidden states it can't see directly, and reads them from what it can see. I want to know whether a variation of Bernie's HMM gets better results, and whether the same logic can be applied to a selection model. Traders call this pressing the winner: find the one that works, build variations of it, test them, and keep narrowing in on what works.

**First, we need to understand what makes Bernie work.**

#### What Makes Bernie Bernoulli Work?

> “There is the plain fool, who does the wrong thing at all times everywhere, but there is the Wall Street fool, who thinks he must trade all the time.”
>
> Edwin Lefèvre, Reminiscences of a Stock Operator (1923)

Bernie is the only true silver lining of these two weeks, and how poorly everything around him performed is what makes it shine. Bernie’s log begins on September 7, 2026. He consumed data for the first week and began trading on September 17.

How does Bernie work?

Bernie watches every trade on the Full Roster close as a win or a loss and keeps a running read on whether the roster is hot or cold. He copies a Selected Book trade only when the read says hot.

- **What he watches:** every SimAccount child, **Selected Roster or no**t. Each time any of them closes a trade, he records a win or a loss and updates his read.
- **What he trades:** only the strategies in **the Selected Roster.**

So a bench strategy can open or shut his gate even though he would never copy that strategy.

Over the four weeks of live selection, the Selected Roster took 148 trades. Bernie copied 63 of them. Those 63 made $54,320, and 51% were winners. The 85 Bernie passed on lost $91,157, and 20% were winners.

Is this a Selected Book story or something larger? It’s hard to know, but Bernie is now the APM to beat and we’re going to discuss 5 Bernie variations that modeled better than Bernie. I’ll be deploring this week as well as a Bernie Selection Model that would have made X over the test period.

Bad weeks are going to happen. The best lessons come from the bad weeks so let’s take a few minutes to review what is the most valuable content on this page: what worked and didn’t over the test period so far.

#### What Worked and What Didn’t

We’ve tested a lot of ideas in nineteen weeks, from volume to selection models. This is what the record says about each one today.

<!-- paywall-break: everything below was behind the subscriber paywall -->

**Start with the windows or Intermittent Alpha**, the idea Wave 4 was built on: trade each strategy only in the hours that have paid it. I have a second machine that has been running 27 of the same strategies all day with no window.

- On the same dates, the windowed versions made $61,460 on 1,778 trades with a worst drawdown of $44,860.
- The all-day versions made $40,286 on 10,330 trades with a worst drawdown of $248,279.

In week 18 the windowed versions lost $36,698 and the all-day versions lost $102,585. The window did what a disciplined trader does. It showed up for the part of the day that pays and went home.

The window isn’t free. Strategy 3 made about twice as much all day, $105,940 against $50,685 in its window. So the window is a drawdown tool more than a profit tool, and the strongest strategies want/need more leash. This is a Wave 5 question.

Two machines also answered a question I didn’t set out to ask: **do these strategies depend on the data feed**? For the most part, no. Of all the trades that both machines took, 93% finished on the same side of zero and 80% landed within $50 a contract. The totals were $42,885 on one machine and $43,565 on the other. It’s two kitchen scales weighing the same bag of flour and reading within a few grams.

**Then volume**. In week 9 I wrote that volume brings obedience to structure, and drew a gate at 34.8M QQQ shares a session. Ten weeks have traded since. Eight were above the gate, and the Full Roster lost $62,630 across them. Two were below, and it lost $13,021.

![](images/fdce7914-8590-4d47-9a9c-aedc6059ee07_1987x832.png)

Volume gives you range. Volume is the wind: it sets how fast the boat moves, and the market still decides where the bow is pointed. I’ll be sharing three volume participation strategies that are performing very well with you by end of year.

That brings up the **positive skew**. The portfolio in general is long the Nasdaq whether I meant it to be or not. These strategies were chosen for how they performed in a rising market, and they lean the way the market was going when they were picked: 3,290 long trades against 2,639 short. In the ten weeks NQ finished higher, the Full Roster made $27,163. In the nine weeks NQ finished lower, it lost $88,104. In week 18 the longs lost $110,115 and the shorts made $22,634. High volume on a rally and high volume on a liquidation are two different markets for a roster built like that.

Next, **the bench rule**: the current selection model we’re using for W4. The idea was to sit a strategy down after a red week. That turned out to be selling the low, like the trader who dumps a stock after one red week and watches it gap up on Monday. A strategy with a positive record averaged $369 the week after a red week, across 75 cases, and $199 after a week that was not red, across 244. The rule kept taking strategies off right before their better weeks, and it took Strategy 3 off at the bottom of a 10% drop. The market fell 10% and then rose 6.7%, and a rule that waits until Friday night to act was a week behind both moves. That lag is what hourly selection in Wave 5 is built to close (atsforwardtest.com).

So which selection rule would have worked? I replayed a family of rules week by week, each one picking with only what was known the Friday before. Each rule gets eighteen weeks. This is how they performed:

![](images/4d00ab1b-ba01-4ad1-9b12-86f30c280b59_1298x790.png)

The winner is essentially a buy and hold of the winners. The best of the winners is nuanced, however.

What this is suggesting: If a strategy is green for the test, leave it on, and **ignore last week**. That rule made $76,162 and stayed green through the four weeks of live selection. Every rule that chased last week or the last four weeks did worse than the same rule without it, and the current model combines two of them.

**Then there is Strategy 3**. It leads the test at $46,280, and I’m still uncomfortable with it. One contract of NQ accounts for 17% of all the week-to-week movement in a 43-strategy roster, and in 14 of the 19 weeks the Full Roster finished green or red right along with it. In other words, when Strategy 3 is on the list, the Selected Book is Strategy 3. When Strategy 3 is off the list, the bench is Strategy 3. Strategy 3 has become the singer who won’t give up the microphone on karaoke night.

Dropping it would cost the roster its best earner: without Strategy 3 the Full Roster is down $107,221 for the test instead of $60,941. What changes in Wave 5 is the correlation. NQ is the only instrument in the roster that’s positive for the test, up $35,910. The ten-year note strategies are down $46,109 and gold is down $28,440. The next wave needs strategies that don’t all move with the Nasdaq’s direction, both trending and mean reverting, long and short, each sized so that no single strategy decides the week.

Lastly, the managers. An APM that copies every trade is leverage on the book. It’s a magnifying glass, and whatever is under it gets bigger. Since November 2 the Selected Book lost $36,837, and the lineup lost $187,623 managing it. Different exits, trading hours and risk budgets didn’t change that. The one thing that did was a manager who said no to more than half the trades.

Boil it all down and **this is what nineteen weeks have taught us so far:**

- The window cut the drawdown.
- Volume gave us range and no direction.
- The roster leaned long because it was picked in a rising market.
- The rules that judged a strategy on its whole record beat the rules that judged it on last week; and,
- The managers that copied every trade made the losses bigger. What worked was a long green record, traded in the hours that pay, under a manager willing to say no.

That is the Wave 5 build: **a larger pool of uncorrelated strategies, selection that updates hourly, and a manager like Bernie on top.**

#### The Bernie APM Variations

Bernie as built bets the hand after a winner and sits out the hand after a loser. He is the control. These are the variations and how the performed when replayed over the same trade log:

- **Full Roster Bernie** keeps the same count and plays every table in the casino, where Bernie plays only the tables the selection model picked that week. He’s there to answer one question: does Bernie need a selection model at all? Over the four weeks of live selection this version made $108,274 in the replay. The same gate on the Selected Book made $52,290.
- **Positive Record Bernie** plays only the tables that have paid over the whole test, every strategy with a positive record, and ignores last week. It is the best selection rule and the best manager put together. In the replay it made $90,289 with an $11,440 drawdown. The only difference from the current model is last week. **The current Selection Model benches a strategy after one red week. This version leaves it on.**
- **Two-Winner Bernie** wants a richer count. He waits for two winners in a row before he puts chips down, and plays half as many hands. He made $63,624 on a $12,017 drawdown.
- **Three-Winner Bernie** is the patient one. He waits for three in a row and took only 154 trades in eleven weeks. He made $26,560, was green nine of eleven weeks, and his worst drawdown was $3,137. This is the version for a trader who cares more about the drawdown than the net.

![](images/8be567a2-92d0-4d8a-8aa8-591e694a8842_1207x574.png)

Every version is better than the control on net income to drawdown. Now what if we paired that with a like minded Selection Model.

#### A Selection Model With Bernie’s Read

We know that Bernie APM and its variations performed well so what would happen if we paired the best performing Bernie APM with the best performing Bernie Selection Model?

The Bernie Selection Model is one sentence. A strategy makes the Selected Book when it is green for the test and its last trade before Friday’s close was a winner. That is about eleven strategies a week.

Then I put Bernie APM on top of it. The selection model picks the strategies on Friday, and Bernie decides trade by trade which of their trades to take. The selection model picks the tables. Bernie picks the hands. Here is every selection rule since week 9, with no manager and then with Bernie managing it:

![](images/05c295ae-2366-41eb-91b1-171b5639faec_1201x394.png)

**The Bernie Selection Model improved every selection rule I put under him, including no selection at all.**

The Bernie Selection Model under Bernie APM made $60,871 with a worst drawdown of $1,770. It was green nine of eleven weeks, including week 18. Nothing else in this post has a record that smooth.

It gives up net to get there though. Bernie on the Full Roster made $108,908, on a drawdown about fifteen times larger. The goal of this test was never the most net profit. It is consistent income at lower risk, net against drawdown, and by that measure the pairing wins.

The pairing starts now with the variations, on its own account.

#### The Selection Model Changes for Next Week

The selection model changes this week, not to the Bernie Selection Model, but to the Positive Record Model. Starting Monday the Selected Book is every strategy with a positive record for the test, AND last week is ignored. That is the rule that won the replay above. Twenty-one strategies make it. Five that the old model benched after a red week stay on: 132, 104, 134, 130 and 41.

The Selected Book for November 30 to December 4, by exact account name:

- SimAccount3_NQ_88min
- SimAccount108v2_min5
- SimAccount42_NQ_86min
- SimAccount99_1400tick
- SimAccount6_NQ_59min
- SimAccount3_NQ_59
- SimAccount14_GC_88min
- SimAccount15_NQ57min_811
- SimAccount14__ES_62min
- SimAccountStrategy49_ZB_90min_50SL
- SimAccount54_NQ_28min
- SimAccount44_NQ16min_00-224
- SimAccount94NQ1000ticks
- SimAccount121A_NQ_1000tick
- SimAccount47_CL_3min_100SL
- SimAccount47_RTY_5min_100SL
- SimAccount132_NQ_OF5min
- SimAccount104_NQ_33min
- SimAccount134_NQ_34min
- SimAccount130_NQ_1000tick
- SimAccountStrategy41ES_22min

That’s the strategy list. If you run Bernie, set his Enabled children to these twenty-one accounts.

#### Final Thoughts

The W4 Selection Model crumbled based on a rule that placed a heavy weight on “last week”. It was a rule in a market that reversed from one week to the next. The lineup lost more than the book it was managing.

One manager held.

That is where the work goes next: variations of Bernie in the forward test, a Bernie selection model paired with him, and a Wave 5 roster that doesn’t hang on one strategy. The big next step is correlation. Wave 5 takes care of that with a much larger pool of strategies from atsforwardtest.com.

I’m really getting excited about Wave 5.

What’s on deck for this week? The Fed is in its blackout ahead of the December 9 decision. ISM manufacturing and job openings land Tuesday at 10:00, ISM services and weekly claims come Thursday, and the November jobs report is Friday at 8:30, with the consensus at 90,000 jobs.

Five weeks remain in Wave 4. Wave 5 starts January 10.

Trade well!

If you have any questions, comments or concerns, please contact me here: Celan at AutomatedTradingStrategies@protonmail.com.
