---
title: 'Jane Street Takes The Seat: $39.6 Billion In Trading Revenue in 2025, More Than Any Big Bank'
subtitle: The Squirrel Does Not Compete With The Hawk, It Takes Notes.
date: '2026-05-08'
updated: '2026-05-09'
url: https://automatedtradingstrategies.substack.com/p/jane-street-takes-the-seat-396-billion
slug: jane-street-takes-the-seat-396-billion
post_id: 196790710
type: newsletter
section: ATS Research
audience: everyone
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- research
wordcount: 1704
comments: 0
reactions: 14
description: The Squirrel Does Not Compete With The Hawk, It Takes Notes.
cover_image: images/6LkMI6uvqZY.jpg
---

# Jane Street Takes The Seat: $39.6 Billion In Trading Revenue in 2025, More Than Any Big Bank

*The Squirrel Does Not Compete With The Hawk, It Takes Notes.*

> [Original post](https://automatedtradingstrategies.substack.com/p/jane-street-takes-the-seat-396-billion) · 2026-05-08 · ATS Research · free

[▶ YouTube video (6LkMI6uvqZY)](https://www.youtube.com/watch?v=6LkMI6uvqZY)

Bloomberg ran a thirteen-minute piece this week on how Jane Street made $39.6 billion in trading revenue last year, more than any of the big banks. They did it with about one percent of the headcount of JP Morgan.

![](images/07b57199-5d8b-48ff-a3a5-fb686bec9bb2_1037x289.png)

No doubt, that’s why Goldman Sachs, Blackstone, and Hellman & Friedman just put $1.5 billion behind a joint venture with Anthropic this week to embed Claude into the operations of **every portfolio company they own**. The next day Jamie Dimon shared a stage with Anthropic's CEO and talked publicly about using Claude Code to model Treasury bid-ask spreads. That is not a coincidence. The same business model that built Jane Street is being deployed in a different commodity, and the banks know it.

The framing of the piece is the usual one. Secretive empire, algos taking over the world, mysterious quants in Lower Manhattan. That said, there were some real takeaways, even if you’re just running a few automated trading strategies on a desktop in western North Carolina.

#### AI Is Automating The Translation Function

Here’s a breakdown/estimate of where Jane Street’s $39.6 Billion in revenue is coming from. The bulk of it is from market making.

![](images/e4417fd0-5061-44bb-b3b1-17a29d5426c5_1121x885.png)

Retail systematic traders have been the prey of this business model for the last decade and most of us did not notice. Every time you place a market order on a futures contract, an equity option, or an ETF, an algorithmic market maker is earning the spread on your trade. Payment for order flow at retail equity brokers is the same dynamic in a different wrapper. The spread is the toll. The toll has been quietly collected for years.

**What is changing now** is that the same structural model is appearing in places retail had not previously been touched. The Anthropic joint venture is one example. There will be many others.

The general pattern is that someone identifies a flow that has to pass through a particular point, builds infrastructure to be that point, locks in captive relationships, and starts collecting the spread. The flywheel does the rest. Anywhere there is asymmetric information, a need for translation between two parties, or a switching cost large enough to make the relationship sticky, the model can be deployed.

Entire teams are being automated in a systematic way using this pattern.

And this is what Anthropic is actually building with that $1.5 billion. The agentic structure is a forward-deployed engineering firm, modeled on Palantir, that places Anthropic engineers and Claude directly inside the operations of every Goldman, Blackstone, and Hellman & Friedman portfolio company.

The goal is to use the latest model (Mythos) to 1) eliminate code vulnerabilities related to cyber security threats and 2) position Anthropic as the irreplaceable middleman. The spread they earn is between what intelligence costs them to provide and what those companies will pay to have it integrated. That flywheel compounds across hundreds of portfolio companies who can’t easily switch providers once Claude is wired in.

That is a market making business model. It is the same business model as Jane Street, applied to a different commodity. Jane Street earns the spread on equity derivatives and bond ETFs. Anthropic plans to earn the spread on intelligence itself, deployed at scale.

The Dimon moment is the giveaway. When Dimon stood on that stage and told the room he had used an AI tool to model bid-ask spreads in his own market, he wasn’t just making a casual product endorsement. He was telling the audience that the next seat to be replaced is the analyst (the first seat was the trader—about a decade ago). Claude Code can do in a few minutes what used to take an analyst two weeks.

The same pattern shows up wherever a translator currently sits.

Legal services, financial analysis, customer support, insurance claims processing, medical triage, and even teaching (in the sense that the translator between a textbook and a student has historically been a human).

In each of these cases, the structural pattern is the same. There is a flow of transactions. The flow must pass through a translator. The translator earns the spread. The automation eats the translator and reroutes the spread to whoever owns the platform.

What makes this emergent business model different from previous waves of automation is the flywheel. Every translation an agent performs **generates** data about how that translation should be done, which improves the next translation, which makes the agent better than the human translator at the same task, which attracts more flow to the agent, which generates more data.

The agent earns the spread. The platform owner collects it.

One thing is certain. Banks are not panicking about being eaten. They are paying entry fees to the next round of the same game, played in a different currency.

#### Jane Street’s Seat Is Market Maker

Jane Street is a market maker. Most of the revenue comes from earning the bid-ask spread, managing inventory, and hedging the residual risk of providing liquidity at scale. Yaron Minsky, who runs the firm’s technology group, said it plainly years ago. The firm is, in his words, “essentially, a middleman.” They have direction in some books, but the core engine is liquidity provision.

Retail systematic traders, *almost without exception*, are doing the opposite job. If you think you’re a small market maker, you will tolerate too much directional risk and call it inventory. Instead, we are taking directional risk. We are consuming liquidity, not providing it. When you place a stop-loss market order at 3:42 AM CT on the Globex session, a firm like Jane Street is the one filling you. They earn the spread. You eat the slippage. The slippage is the cover charge for being directional.

Let’s talk about how this translates to our goals:

- ***EV obsession over P&L obsession.*** Jane Street’s internal culture is famously focused on whether a decision was correct in **expectation**, not whether it worked out. I think this is the right way to grade a systematic strategy too. The Sequencer APM redesign last quarter swapped win-probability thresholds for EV-based filtering and improved 131 percent in backtests. That is the same instinct, scaled down.
- ***The goal is sizing by edge, not by feeling.*** Size up when conviction is high. Size down or skip when it is not. Jane Street does this with quote width and position limits. We do it with p_hit bands.
- ***Hedge everything you can hedge.*** This one is rarer at retail. Most retail systematic traders run unhedged directional books because hedging feels like leaving money on the table. Jane Street would not recognize that as a coherent statement. If you can hedge a risk for less than the cost of carrying it, you hedge. I am currently looking into a strategy that uses the tick ratio between MNQ and NQ to determine direction (NQ is institutional, MNQ is retail) and then uses MNQ to hedge the NQ position. Look for a post that introduces the Tick Ratio Indicator shortly.
- ***Infrastructure as alpha.*** Custom tooling is not a sunk cost. The ATS Bar Frequency Curve indicator did not move the strategies, but it moved how clearly we could **see** the strategies.

What does not transfer?

- ***The market making job itself.*** I can’t pretend I’m providing liquidity when I’m taking it.
- ***The infrastructure arms race.*** We are not going to win on latency. I am not in the colo cage. The good news is that almost none of the strategies a small shop runs need sub-millisecond fills.

The reason Jane Street is interesting is not that they are a market maker. The reason Jane Street is interesting is that they figured out how to own a seat. The market making is the activity. The seat is the asset.

#### The Retail Seat: Automated Portfolio Managers (APMs)

A seat is the position in a flow of transactions where the flow has to pass through you. Buyers on one side, sellers on the other, and a market maker in the middle who earns the spread on every round trip. Strategies on one side, capital allocation on the other, and an APM in the middle. The strategies are not the asset. The strategies are inventory. The forward test is the supply chain. The APM is the seat.

In the same way that a market maker earns the bid-ask spread on every round trip, the APM earns what I would call the routing spread, which is the difference between what your strategies would produce if you took every signal at full size and what they actually produce when something decides which to take, which to skip, which to size up, and which to size down.

![](images/7b7054cb-ede0-4547-9ec0-fc72740eaf1e_2370x1776.png)

The APM is the structural reason a small shop can run forty or two hundred strategies without going insane, because the APM is what allows the operation to scale beyond the human attention of one trader.

#### Final Thoughts

Like Millennium, Jane Street is famously secretive. The Bloomberg piece leans into that. The secrecy is real, but it is not protective of a magic recipe. It is protective of the system.

The Bloomberg piece ends on the question of how long Jane Street can keep growing at this rate, with the implication that they are quietly eating Wall Street. Perhaps. The more interesting question, from a smaller tree, is what kind of firm they are an example of. They are an example of what happens when you let a particular flavor of weird, patient, systematic people compound for a long time.

That is a thing a shop of any size can try to do. Not the scale, not the colo cage, not the trading revenue figure that puts a bank’s whole markets division to shame, but the temperament. The willingness to sit with the work long enough that the work starts to teach you back.

**A quick housekeeping note before I sign off.** I am going to have to push the Wave 3 start date to May 17 to conduct further testing, but I will be introducing two APMs instead of one (three updated Hadiya PMs, Sentinel and Selene). Sentinel is my current favorite.

These are truly amazing times.

Questions, comments, suggestions: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)
