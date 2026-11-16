---
title: 'Automated Trading Strategy #82: God''s Touch'
subtitle: Inspired By AI
date: '2024-05-02'
updated: '2024-05-02'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-82-gods
slug: automated-trading-strategy-82-gods
post_id: 144177290
type: newsletter
section: Strategy Descriptions
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
strategies:
- '82'
wordcount: 1720
comments: 0
reactions: 3
description: Inspired By AI
cover_image: images/photo-1633974026122-2861ae7b6087-7d4301c424.jpg
downloads:
- file: downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER LICENSE AGREEMENT (EULA) .pdf
  source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing
- file: downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/Strategy82.zip
  source: https://drive.google.com/file/d/1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/view?usp=sharing
---

# Automated Trading Strategy #82: God's Touch

*Inspired By AI*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-82-gods) · 2024-05-02 · Strategy Descriptions · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Even with forward tests, there is no guarantee that performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

##### **Housekeeping:**

##### First, I want to say thank you to everyone for all the well wishes. All subscribers have received one month (not 2 weeks as previously stated) added to your subscription due to the delay. If you did not receive the comped subscription, please let me know.

##### Second, this will be the last strategy published through ATS. The focus going forward will be on research and improving the strategies that have already been published. That research will be shared through [ATS Research](https://atsmini.substack.com/) and applied to strategies within ATS. To read more about the transition, click [here](../../newsletter/2024-04-01-ats-is-changing-focus/index.md).

##### Please let me know if you have any questions.

---

![a close up of a board game with black and white balls](images/photo-1633974026122-2861ae7b6087-7d4301c424.jpg)

*Photo by Elena Popova on [Unsplash](https://unsplash.com)*

> Gentlemen should not waste their time on trivial games -- they should study Go.
>
> -- Confucius, The Analects, ca. 500 B.C.E.

The first game mastered by AI was tick-tack-toe in 1952. Checkers followed in 1994. Then in 1997 Deep Blue beat Garry Kasparov at chess. Next in line was the game Go.

The game of Go originated in China over 2,500 years ago. The rules of the game are deceptively simple: place black or white stones on the board to capture the opponent's stones ***or*** surround empty space to create territory.

Described as requiring more intuition and “feel” than the game of chess, it was considered the pinnacle or ‘holy grail’ of AI research to create an algorithm that could beat a human at the game of Go. With more possible moves than the number of atoms in the universe, this challenge required a more exhaustive approach.

> Traditional AI methods—which construct a [search tree](https://en.wikipedia.org/wiki/Search_tree) over all possible positions—don’t have a chance in Go. So when we set out to crack Go, we took a different approach. We built a system, AlphaGo, that combines an [advanced tree search](https://en.wikipedia.org/wiki/Monte_Carlo_tree_search) with [deep neural networks](https://en.wikipedia.org/wiki/Deep_learning#Deep_neural_networks). These neural networks take a description of the Go board as an input and process it through 12 different network layers containing millions of neuron-like connections.
>
> [AlphaGo](https://deepmind.google/technologies/alphago/)

The team at Google trained the system on 30 million moves from games played by humans. They did this until it could predict the ‘human move’ 57% of the time. The next step was training on ‘itself’ in a trial-and-error process known as ‘reinforcement learning’.

> We created AlphaGo, an AI system that combines deep neural networks with advanced search algorithms. One neural network — known as the “policy network” — selects the next move to play. The other neural network — the “value network” — predicts the winner of the game.
>
> [AlphaGo](https://deepmind.google/technologies/alphago/)

Both programs are constantly evolving based on the last move. In the same way that [conditionals](https://ninjatrader.com/support/helpGuides/nt8//NT%20HelpGuide%20English.html?statistics_definitions.htm) are used to define the ‘policy framework’ for automated trading strategies, and [statistics](https://ninjatrader.com/support/helpGuides/nt8//NT%20HelpGuide%20English.html?statistics_definitions.htm) are used to define the value of those conditionals, AlphaGo was created to use a conditional set based on ‘deep’ knowledge and a prediction model that evaluates and applies that knowledge.

Finally, AlphaGo was ready for a live game against a human. The team at Google invited Fan Hui, the reigning three-time European Go champion, to Google’s London office for a challenge match. Here’s a video from that event:

[▶ YouTube video (SUbqykXVx0A)](https://www.youtube.com/watch?v=SUbqykXVx0A)

The two played 5 games. AlphaGo won all 5 games. The results were subsequently published in [Nature](http://www.nature.com/nature/journal/v529/n7587/full/nature16961.html).

Next up was the legendary match in Seoul with Lee Sedol—the top Go player **in the world** at the time. Another five games were played, but AlphaGo did not win all five games this time. As the story goes Sedol played “Move 78” (aka *God’s Touch*) in game four. The move had a 1 in 10,000 chance of being played and allowed Sedol to win the game, but that’s not the full story. What’s often left out is “Move 37” in game two.

“Move 37” was played by AlphaGo in game two. It ***also*** had a 1 in 10,000 chance of being used. The move was described as being not only pivotal, but ***creative.*** Could it be that AlphaGo’s use of Move 37 in Game 2 ***inspired*** Sedol’s use of “God’s Touch” in Game 4?

I believe the answer is yes because AI has improved my own chess rating. Every morning I play an AI called ‘Magnus’. It is based on the Norwegian chess Grandmaster Magnus Carlsen. His peak rating of 2882 is the highest in history.

I hate Magnus (the bot, not the person). It is impossible to beat and says the most insufferable things, but my game-play improves every time I play against it. I wonder if we can use the same logic to help us on our hunt? Perhaps Ninjatrader’s AI generative tool (*[AI Generate](../2023-07-28-automated-trading-strategy-70/index.md))* can help us to Frankenstein our very own holy grail?

To that end, I’ve been forward testing AI generated strategies since January 1 of 2024. If I look at which strategies have performed the best, there IS a discernible pattern. In particular, the use of one tool/technique that I’ve never used in any of the 80+ strategies published prior to this one. I wondered if I could use the same technique to improve all strategies in the ATS portfolio. Certainly, I was going to use it to create Strategy 82.

These are the backtest/optimization results of Strategy 82 over the last year:

![](images/7b5bcbb7-b154-48a0-a780-d0b2822c0762_2186x335.png)

My apologies for the small font. Please click on the picture to enlarge. Note to subscribers, please scroll down to view the parameters used to achieve these results.

This Strategy 82 portfolio has a total profit factor of 5.12 and a net profit of $112K on 371 trades, but what I like most about this strategy is the ultra-low MAE across instruments, and on both short and long positions. This has become a desirable attribute after a few bad trades in the Live Test. These ‘bad trades’ were caused by cancelled orders due to overlapping trade signals on the same instrument (NQ). As much as I like NQ for its volatility, it can’t be used to run multiple strategies. And, as much as I like volatility, I’m no a fan of whipsaw prices — unless I can take advantage of it. The challenge is finding a strategy that can perform well across **multiple instruments** AND help to reduce this whipsaw effect by **taking profits often**. What I’ve noticed is that certain AI generated strategies do this far better than others. These strategies all have one thing in common and I used this attribute to create Strategy 82.

### Strategy 82 Description, Command Structure & Download (C#): Inspired by AI

Strategy 82 uses an indicator AND an attribute that I’ve never used before. They are:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- The SLOPE of the linear regression
- Parabolic Stops

I’ve used linear regression, but not the slope, which essentially tells you how strong the trend is. The steeper or higher the slope, the stronger the trend. It is a lagging indicator, but very useful. At a high level, we can use the 0 line as a conditional for trend direction.

A parabolic stop is then used to help accelerate the stop order if the market accelerates in one direction. So, the stop moves as price accelerates. The inputs of the parabolic stop allow for the use of variables to find the best parameters to use. Those variables are represented in Strategy 82 as V1, V2, V3 and Floor Value. They represent the Acceleration, Acceleration Max, Acceleration Step and Floor Value of the parabolic stop, respectively. You can read more about the function of NT’s parabolic stop order [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?setparabolicstop.htm).

Here’s a gallery of screen shots from the Strategy Builder followed by the settings to run the backtest/optimization on:

![Ninjatrader 8 Strategy Builder Slides For Strategy 82](images/b65a695d-0183-4b9f-b880-9bc560d6861d_818x552.png)

![Ninjatrader 8 Strategy Builder Slides For Strategy 82](images/7cedce1c-dfca-4004-bfce-d5d4f3c275ce_825x547.png)

![Ninjatrader 8 Strategy Builder Slides For Strategy 82](images/fbd98133-dac5-4944-9d30-b61c53edf2eb_824x548.png)

![Ninjatrader 8 Strategy Builder Slides For Strategy 82](images/a489827a-9c5e-4c92-86a3-2e0980285456_824x551.png)

![Ninjatrader 8 Strategy Builder Slides For Strategy 82](images/a77353f1-8673-4d99-af0f-72fbb66b7a88_826x550.png)

![Ninjatrader 8 Strategy Builder Slides For Strategy 82](images/0de515ca-f30e-40e2-96fe-91de99bf4093_330x1535.png)

*Strategy 82*

Note the strategy was originally called “LinReg6”. Also note that trades are made between a certain time frame and only on Wednesday, Thursday and Friday.

I also want to talk a bit about how I used NT’s Genetic Algorithm to find the best parameters.

If you follow this newsletter, you know that I’ve used the Genetic Algorithm before (click [here](../../newsletter/2023-11-18-automated-trading-strategy-75-the/index.md) to read more about how to use it). It is the best way to optimize a strategy with more than two variables. While brute force optimizations give all possible combinations, it can also require a lot of computing power. One way to get around this is with the use of the Genetic Algorithm to run the optimization. I provide a screen shot of the settings I use for the Genetic Algorithm to obtain the best results in the Gallery of Strategy Builder tabs above.

Here’s a look at the results from the Strategy 82 backtest that **includes** the parameters generated from the genetic optimization:

![](images/40827a9a-b30d-48a6-b6c5-0921f49224e0_2185x347.png)

Again, my apologies for the small font. Please let me know if you need help. It’s important to note that these are only guidelines. I advise you to use the Genetic Algorithm yourself to see which parameters you come up with. I also like to run the Genetic Algorithm a few times to make sure the results are roughly the same. I’ve also found that you need to run at least 30 generations to get the best results.

Future iterations of this strategy will develop a way to allocate more capital to trades made with a higher/lower slope in tandem with the intercept.

The hunt continues…

If you have any questions, comments, suggestions, please contact me at the email below.

Contact: AutomatedTradingStrategies@protonmail.com

---

### Download Strategy 82 for NinjaTrader 8 (C#):

By using and/or downloading any of the software on ATS, you also agree to the terms and conditions of the [end user agreement](../../../downloads/gdrive/end-user-license-agreement-eula__1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/END-USER%20LICENSE%20AGREEMENT%20%28EULA%29%20.pdf "source: https://drive.google.com/file/d/1Ozgw2Ywm59SVeSuoxQ-wu85A1dZgPzQv/view?usp=sharing").

### Click [here](../../../downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/Strategy82.zip "source: https://drive.google.com/file/d/1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/view?usp=sharing") to download strategy 82

Download the Strategy to your desktop, keep them in the compressed .zip file.

From the NinjaTrader Control Center window, select the menu Tools > Import > NinjaScript Add-On

Select the downloaded file from your desktop

If you've never used/run a strategy in NinjaTrader 8, NinjaTrader provides instructions [here](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?running_ninjascript_strategies.htm).
