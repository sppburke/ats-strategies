---
title: 'The Thorp Shuffle: Hunting the Order the Market Hasn’t Erased'
subtitle: 'Ed Thorp made his fortune at the blackjack table and then as a hedge fund manager on one idea: you can’t know the next card, but you can know when the odds lean in your favor. '
date: '2026-11-11'
updated: '2026-11-11'
url: https://automatedtradingstrategies.substack.com/p/the-thorp-shuffle-hunting-the-order
slug: the-thorp-shuffle-hunting-the-order
post_id: 222669178
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
tags:
- shuffle cards
- openAI
- hedge fund
- math proofs
- Thorp
strategies:
- '251'
- '252'
- '253'
wordcount: 2475
comments: 0
reactions: 4
description: 'Ed Thorp made his fortune at the blackjack table and then as a hedge fund manager on one idea: you can’t know the next card, but you can know when the odds lean in your favor.'
cover_image: images/aa883158-4644-42b0-bea9-e9c513164f98_609x1000.jpg
downloads:
- file: downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/Strategies 251,252,253.zip
  source: https://drive.google.com/file/d/1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/view?usp=sharing
---

# The Thorp Shuffle: Hunting the Order the Market Hasn’t Erased

*Ed Thorp made his fortune at the blackjack table and then as a hedge fund manager on one idea: you can’t know the next card, but you can know when the odds lean in your favor.*

> [Original post](https://automatedtradingstrategies.substack.com/p/the-thorp-shuffle-hunting-the-order) · 2026-11-11 · Strategy Descriptions · paid subscribers

![](images/4b4b8aec-5502-4005-a1f9-7c10a45f4fac_1021x434.png)

**[For Links To All Strategies Click Here](../2021-08-06-strategy-descriptions/index.md)**

---

On Sunday night, the 26th of October, OpenAI put [two new proofs online](https://openai.com/index/building-scientific-understanding-with-academic-communities/) from an internal model nobody outside the company has used. I spent the following Monday surfing through the 373 family summaries for anything that touches a market. Three did.

The first continues the Navier-Stokes story; I’ll update those strategies in a few weeks once I have more data. The second, family 376, is also an extension of Navier-Stokes. It shows that there is no formula that tells you *where* a forced flow ends up. You have to watch it run. Markets are forced flows, with news, order flow and liquidations as the force, so there is no formula for where price ends up. There is only the flow while it runs.

That does not make price unknowable, however, it simply changes the question from where will price be to which way does the next bar lean, and for how long. **That is a probability, not a destination**. Put that in your back pocket for now. The main takeaway is that we might want to start thinking in terms of probabilities rather than price.

The third, family 238, is about cards. I mean what better way is there to model out probabilities than a deck of cards? Cut a deck in half, then card by card flip a coin to decide which half drops the next card. **How many of those shuffles erase every trace of the deck’s original order?**

So the question “how many [Thorp shuffles](https://doi.org/10.2307/2284510) until a deck is fully random?” had no proven answer for fifty years, and **now it does.** The answer is small and grows slowly: it depends on the logarithm of the deck size, so doubling the deck adds about one shuffle. A deck of a thousand cards needs on the order of ten shuffles, a million cards about twenty. Before you reach that number of shuffles, the deck still carries *traces* of its original order. After it, nothing is left.

What exactly does “remembers” mean and how does it pertain to the market?

It means the deck’s **arrangement is still predictable** from where it started. Shuffle a sorted deck once and the ace of spades is far more likely to be near the top than the bottom. That skew is the memory. It is what a card counter reads, and it is what vanishes at heavy shuffle time, when every card is equally likely to be anywhere.

So for a card counter, the takeaway is that when the probabilities are in your favor (low shuffle), play the game; likewise, when the probabilities are not in our favor (high shuffle), you should walk away.

Let’s take a look at an illustration of this idea. The first block represents a perfectly sorted deck of cards with no shuffle and a high probability of “memory”. In the middle column of the picture the odds are mixed, and this is the place card sharks dive in because the odds are still their favor. The right box represents full shuffle, and is completely random. It has no memory.

![](images/e98410aa-5cfe-4bf8-aacd-1471740c241f_1059x519.png)

This ‘shuffle’ has a name. The Thorp shuffle. Ed Thorp. That is where I sat up in my chair and started composing this post.

#### The Man Casinos Shuffled Against

If the name Ed Thorp doesn’t ring a bell, allow me to refresh your memory. Thorp beat blackjack with arithmetic, got himself banned from half of Nevada, took the same idea to Wall Street and ran one of the first quantitative hedge funds for nineteen years without a losing quarter. He called Bernie Madoff a fraud in 1991, seventeen years before the rest of the world caught up. Casinos answered his blackjack theories by shuffling more often.

Thorp was born in Chicago in 1932, trained as a physicist at UCLA, then switched to a PhD in mathematics. In 1958 he was a young instructor at MIT with a problem that interested nobody else in the department. He had noticed that blackjack is not a game of independent hands. Every other casino game resets.

Roulette doesn’t remember the last spin.

Dice don’t remember the last roll.

Blackjack is different, because a dealer who doesn’t reshuffle after every hand is dealing from a deck that remembers which cards are gone. **When the cards left in the shoe are rich in tens and aces, the player has the edge. When they are poor, the house does.**

The edge was small, a percent or two, and it came and went. Thorp worked out how to track it with a running count, and he borrowed a formula from John Kelly at Bell Labs to decide how much to bet when the count was in his favor. Bet big when the deck is sorted your way. Bet the minimum, or walk, when it isn’t.

Then he tested it.

A professional gambler named Manny Kimmel put up $10,000, and over one weekend in Reno and Lake Tahoe the math professor turned it into $21,000. He wrote the method up in **Beat the Dealer** in 1962.

![Beat the Dealer: A Winning Strategy for the Game of Twenty-One: Thorp, Edward O.: 9780394703107: Amazon.com: Books](images/aa883158-4644-42b0-bea9-e9c513164f98_609x1000.jpg)

It sold more than 700,000 copies and made the New York Times bestseller list, which meant every pit boss in Nevada had read it too.

The blackjack edge came from counting. The roulette edge came from physics.

At MIT Thorp teamed up with Claude Shannon, the man who invented information theory, and **from 1960 to 1961**, mostly in Shannon’s basement, the two of them built what is generally called the first *wearable* computer to beat roulette.

How did they do this?

So a roulette wheel obeys mechanics for a few seconds after the croupier releases the ball. Time the ball and the rotor and you can say which eighth of the wheel the ball will fall in. One partner clocked the wheel with a toe switch hidden in a shoe. The other heard musical tones through an earpiece and bet on that stretch of the wheel.

![](images/a1fc554e-4340-4e6b-b226-3f376e5381f5_726x742.png)

The wires broke constantly, but the edge was enormous, around 44% in their favor by Thorp’s account. Nevada banned devices like it in 1985.

In **November 1969** Thorpe and Jay Regan launched Convertible Hedge Associates, later renamed Princeton/Newport Partners. By Thorp’s own figures the fund returned 19.1% a year before fees and 15.1% after, from November 1969 to the end of 1988, with *no losing quarters*. It only closed when a federal racketeering investigation tied to the Drexel Burnham circle forced it to liquidate. Several of the firm’s principals were convicted (those convictions were later overturned). Thorp was never charged. He went on to run Ridgeline Partners **from 1994 to 2002**, one of the early statistical-arbitrage funds.

In 1991 a client asked Thorp to look at a fund that was producing steady returns month after month. Thorp went through the trade confirmations and found option trades larger than the entire exchange volume for those days. The fund was Bernie Madoff’s. Thorp told the client to get out, seventeen years before the collapse.

There’s one common thread throughout Thorp’s career: he never predicted an outcome. He **exploited the probabilities**:

![](images/e5d1e3b4-f6fa-435c-902f-a3d34695bfd9_1605x371.png)

His method has three parts, and they are the program for the three strategies from this post:

- Define randomness: know exactly what a fully shuffled deck looks like, meaning what pure chance would produce.
- Find the order: the moments, places and conditions that are measurably not random.
- Eliminate the randomness: hedge out everything except that order, then size the bet to it.

Who cares? How does this relate to the hunt?

A market shock is a freshly sorted deck.

A big order, a news hit or a forced liquidation leaves structure behind. After enough shuffles the structure is gone and price is a coin flip again. Until then, however, the market has memory, and it comes in two kinds. The first is direction: whether the last move tells you anything about the next one. The second is price levels, support and resistance, which we already know exists and which I’m testing now. Both are trader questions. A follow-up post will take the second. This one takes the first, and it’s the one Thorp asked at the blackjack table. It’s not about predicting the next card, but whether the deck is still sorted, and which way.

So I counted order flow around big market events. Most are are coin flips, but several were not. At 13:30 the odds lean toward reversal: the first move after 13:30 gets faded more often than not. At 8:30, right after the scheduled numbers, the odds lean toward continuation, and the lean dies the way a shuffle should. The first five minutes predict the next with a correlation of 0.43, the step after that 0.16, the one after 0.07. [Bayer and Diaconis](https://www.stat.berkeley.edu/~aldous/157/Papers/bayer_diaconis.pdf) showed a deck of 52 needs about seven riffle shuffles to go random. NQ needs about ten minutes after 8:30.

Thorp’s edge at the table was never that he knew the next card. He knew when the odds leaned, by how much, and when to stop. Each experiment/strategy below is one of those bets. All three trade one NQ contract on a one-minute chart (so the can be easily ported to MNQ).

The three went live on NinjaTrader 8 simulation accounts on October 27, one contract each, against a live feed. Two weeks in, the record shows eight trades and $17,965.

![](images/bfbd9b79-6d89-49d4-96e7-cbcd04293339_1179x331.png)

Here’s a quick overview of each strategy works. Each strategy is available for download below as open source code:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- ThorpHotSpotNQ (Strategy 251) is the card count. It makes one trade a day. Medium-size moves reverse nearly three times in four, and the biggest moves don’t reverse at all, which is the deck telling you to walk. Over 66 in-sample trades it made money in all three date slices, $4,420 net with a profit factor of 1.6. I can’t tell you why 13:30 is special. The only event on the calendar at 13:30 is lunch ending in Manhattan. I guess whether a returning desk is what gets faded is part of the experiment.
- ThorpReleaseClockNQ (Strategy 252) is the roulette bet. It measures the move from 8:30 to 8:36, follows it, and exits at 8:41, every weekday. The next five minutes continue less than half the time. The edge is not frequency. It is size, like a wheel that pays rarely and pays big: the few days the number is large, the follow-through is large with it. That is a harder bet to sit through. It is in the set because a sorted deck is the whole theory, and the forward test will say whether size pays for frequency, but it’s not my favorite.
- ThorpEventEveNQ (Strategy 253) is the Madoff tell, run in reverse. [Lucca and Moench](http://ttps://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.html) found in 2015 that most of the stock market’s gains arrived in the 24 hours before Fed announcements. The paths before a number are narrower, not more directional. The strategy holds long for the 24 hours before each FOMC, CPI and payrolls release, flat for the number, with a 200-point stop. It is here as a control. Thorp got rich on edges nobody had noticed and stayed rich by not betting the ones everybody had.

Eight trades is not performance, but it gives us something to work from and the November 10 morning CPI trade gives a great example of how this works.

The CPI landed at 8:30 and NQ fell from 27,919.75 at the 8:30 close to 27,758.75 at the 8:36 close, 161 points in six minutes. That is the sorted deck. The information arrived in order, and the market had not yet mixed it away. The rule follows the first five minutes, so it sold at 27,750.75 on the 8:36 close and bought back at 27,655.00 at the 8:41 close, 95.75 points, $1,915.

![](images/a43e9a09-2ff2-4ebd-9769-92e65f1ea4cc_851x459.png)

Then watch what happens next. By 8:47 NQ was back at 27,738, above the entry. The deck reshuffled in about ten minutes, which is the mixing time the map measured in June through October, and it is the reason the exit is at 8:41 and not later. Hold the follow to 9:00 and you hold into the reversion. Thorp left the table when the count went flat. The clock rule leaves at 8:41 for the same reason.

Thorp’s insight was never a formula. It was a way of perception. Randomness is the default, and the edge lives in the places where the shuffle hasn’t finished.

Each strategy is available for download below as open source code.

*If you have any questions, comments or concerns, please contact me here: Celan at AutomatedTradingStrategies@protonmail.com*

---

### **[Download Strategies 251, 252 and 253 here](../../../downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/Strategies%20251%2C252%2C253.zip "source: https://drive.google.com/file/d/1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/view?usp=sharing")**

***There are no refunds once strategy files have been accessed.***

- Strategy251: the 13:30 fade (ThorpHotSpotNQ)
- Strategy252: the 08:30 follow (ThorpReleaseClockNQ)
- Strategy253: the 24-hour hold before FOMC, CPI and payrolls (ThorpEventEveNQ)

You get the source, three `.cs` files. Nothing is licensed and there is no key.

**Install**

1. Download the `.zip` from the link above and unzip it. Inside are `ThorpHotSpotNQ.cs`, `ThorpReleaseClockNQ.cs` and `ThorpEventEveNQ.cs`, plus the `research/` folder behind the numbers in this post.
2. Copy the three `.cs` files into `Documents\NinjaTrader 8\bin\Custom\Strategies\`.
3. In the NinjaTrader Control Center, go to `New > NinjaScript Editor`, then press F5 to compile. All three build together; any error shows at the bottom of the editor.
4. Open the `Strategies` tab in the Control Center, right-click inside it, and choose `New Strategy...`.
5. Pick one of the three from the list. Set the instrument to NQ, the data series to 1-minute, and the trading hours to `CME US Index Futures ETH` (the 24-hour session). Choose a simulation account. Leave the inputs at their defaults; those are the rules in this post. Click OK.
6. Tick the `Enabled` box on its row. Repeat for the other two. They run from the Strategies tab, no chart required.

Quick note on Event Dates: Event dates are typed in, not fetched. Strategy253 carries its own list of FOMC, CPI and payrolls dates as a parameter called “Event times” in the strategy settings, in Eastern time, one date per entry in the form 2026-12-04 08:30, separated by semicolons. The shipped list runs through 10 December 2026. After the last date the strategy stays enabled but will not trade, and it will not tell you why. Before then, open the strategy’s parameters and add the next dates from the [BLS and Federal Reserve calendars](https://www.bls.gov/schedule/news_release/cpi.htm, https://www.bls.gov/schedule/news_release/empsit.htm, https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm). Do this on every instance you run.

Each one writes `trades.csv` and `sessions.csv` to `Documents\ATS\{StrategyName}\`, so your record comes out in the same shape as the one in this post. EventEve’s event list is in its `Event times` input and ends December 10, 2026; add dates there as the BLS and the Fed publish them.
