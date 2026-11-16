---
title: AI and Agentic Workflows in Algorithmic Trading Systems (Part 2)
subtitle: 'Unearthing Alpha: The Race Is On'
date: '2025-01-29'
updated: '2025-02-04'
url: https://automatedtradingstrategies.substack.com/p/ai-and-agentic-workflows-in-algorithmic
slug: ai-and-agentic-workflows-in-algorithmic
post_id: 155872437
type: podcast
section: Podcast
audience: only_paid
entitlement: full
tags:
- podcast
wordcount: 1670
comments: 0
reactions: 5
description: 'Unearthing Alpha: The Race Is On'
cover_image: images/transcoded-1738100289.png
---

# AI and Agentic Workflows in Algorithmic Trading Systems (Part 2)

*Unearthing Alpha: The Race Is On*

> [Original post](https://automatedtradingstrategies.substack.com/p/ai-and-agentic-workflows-in-algorithmic) · 2025-01-29 · Podcast · paid subscribers

**🎧 Audio:** [Building Effective LLMs Agents(1).wav (17:04)](media/building-effective-llms-agents-1.mp3) · [transcript](media/bd9d19e0-0e0b-45de-aaa8-9b695e01ff44.transcript.md)

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. This is for educational purposes only. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

I am looking for a few people to help refine Strategy 91: [Applying Complex Systems Theory to Automated Trading](../../strategy-descriptions/2025-01-27-from-sand-piles-to-trading-piles/index.md). Please let me know if you have any interest.

---

### Some Context…

Around the early 2010s, companies like Orbital Insight and RS Metrics began analyzing satellite photos at scale. They initially focused on counting cars in big-box retailer parking lots—think Walmart or Home Depot—to predict foot traffic before quarterly earnings were released. Oil traders also latched onto this technique by monitoring the shadows cast by oil storage tanks, which provided a hint as to how full the tanks really were. Meanwhile, agriculture-focused outfits such as Descartes Labs and Tellus Labs used similar images to assess farmland health and crop yields.

At first, hedge funds enjoyed a near-exclusive edge. They could, for example, spot surging consumer traffic or unexpectedly high oil inventories days or even weeks before traditional government reports confirmed the trends. By 2016 numerous data providers were packaging these same metrics. The imagery—once a carefully guarded secret—became widely available, so the signal became less *unique*. At that point, any firm wanting an edge had to develop proprietary algorithms and special insights rather than rely on the data alone.

Even before satellite imagery hit the mainstream, a small group of macro traders began leveraging the Automatic Identification System (AIS), which large vessels use to broadcast their positions and routes. By 2008, hedge funds realized these shipping signals could offer a powerful early read on global trade. By the early 2010s it had become a standard component of professional research rather than a ‘*secret weapon’*.

These examples illustrate a life cycle common to many alternative data sources, especially if they are the product of new technology. Over the past two decades, hedge funds and proprietary trading firms have tapped into even more creative and granular sources of information to gain ***an edge*** and **now they’re doing it with AI agents.**

If we scale back and look at this along a timeline, the pattern seems to be: 1) new technology creates new data streams, 2) early adopters find unique signals, 3) the advantage exists until wider adoption, and then 4) the market becomes efficient. So there’s an arms race of sorts going on **right now** among traders and unlike the early 2010s, you don’t need teams of analysts to get in the race. AI agents allow you to create your ***own*** team of agentic analysts.

Whether you're a trader or tech enthusiast, or simply curious about how AI is shaping our future, you're in the right place. [Part 1](../2025-01-24-ai-and-agentic-frameworks-in-algorithmic/index.md) of this series was an introduction to AI agents. In Part 2, we talk about some best practices for agentic workflow. It isn’t just about the agentic ‘goal’, it’s about using the best workflow to meet that goal.

### Agentic Workflows & Goals

There's a difference between agentic workflows and goals. They are usually fused together, but it’s helpful to think about them as separate parts: both are important to the development of an accurate and cost efficient AI agent.

When I say workflow, what do I mean?

Here’s one example that shows data coming from data sources (Yahoo Finance, Options Data and RSS Feeds), flowing into some data aggregators, and then on to LLMs for analysis and signal generation:

![](images/39a09674-2bcd-4c92-8a25-311794f62734_1136x1388.png)

This is a generalized overview of agentic workflow, but it doesn’t really take the agent’s goal into consideration.

Anthropic, the creator of the LLM Claude, recently published one of my favorite overviews on agentic workflows titled: [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents). It contains several examples of different workflow “types” and when to use them.

This is an example of a workflow referred to as “Prompt Chaining”:

![](images/540aa0cc-8c86-4a47-a0fa-fd5870fe3550_1800x750.png)

**Prompt chaining decomposes a task into a series of steps or modules, where each LLM processes the output of the previous one.**

This is useful for decomposing a goal into smaller tasks.

And this is an example of the *routing* workflow:

![](images/4a5f2b90-0794-4a33-9816-d783af65d231_1800x750.png)

*Routing classifies an input and directs it to a follow-up task. This workflow allows for separation of task which can to build more specialized prompts.*

Routing is useful for when you have a complex goal that might be handled better by multiple LLMs. You may want to route easy questions to ChatGPT4 and harder questions to the o1 model. Or you may use the o1 model for analysis, Claude 3.5 for evaluation, and Gemini for validation. This could help to optimize costs and speed—not every question needs the latest model.

Here’s an example of the *parallelization* workflow which might be used when there’s a need for several perspectives on the same piece of data.

![](images/df41f16b-3dc4-44f4-870e-752f61a7faee_1800x750.png)

Here’s one of my favorite, the evaluator-optimizer workflow:

![](images/ead271aa-8397-4a01-9c9a-76db3cb9bbe5_1800x750.png)

This is great for validating and auditing generated data because in general, agents are better at evaluating data than generating it. It is especially useful between two agents with *the same or similar goals.*

All of these show different ways of pulling data together, processing the data and then sending that data on for analysis or evaluation in an effort to reach a **goal**.

Now let’s talk about getting the “goal” right because it’s critical—personally, I think it’s more important (and difficult to create) than the workflow. It involves knowing the output that you want and crafting that request into the most effective prompt.

### Agentic Goals: Unearthing Alpha

The following are just a few examples of the creative goal oriented workflows that are allowing traders and hedge funds to *unearth alpha* from new data, manage risk more proactively, and better justify decisions in a world where regulatory scrutiny and complexity are ever-growing:

<!-- paywall-break: everything below was behind the subscriber paywall -->

- **Multi-agent Real Estate Assistant**: one agent gathers and cleans real estate listing data; another agent ingests foot-traffic data from geospatial providers; a third agent merges these sets for predictive modeling. The resulting signals feed into a REIT strategy or can act as a macro factor in a broader portfolio.

- **Regulatory Analyst:** a specialized large language model (LLM) agent that constantly monitors EDGAR (U.S. SEC), European regulatory sites, and other global equivalents. The agent summarizes the nature of insider buys/sells, new lawsuits, or material changes, ranks them by severity, and surfaces potential red flags or green lights for investment.

- **Commodities Analyst:** an agent that ingests satellite data, official climate reports, and NGO data streams. Monitors crop health via satellite imagery. Models and forecasts future climate-related risks, then scores each affected company or commodity based on probable impact. Cross-reference with food processing facility energy usage. Could predict food commodity price movements and possibly restaurant chain performance.
- **Insurance Analyst**: An agent that monitors drought conditions and fire risk using satellite data. Can also track insurance company job listings in claims processing and cross-reference with real estate listings/price change. Might be able to predict insurance sector impacts and real estate market shifts. Secondary effects may trickle down to building material suppliers and disaster recovery companies.

For the most part AI Agent goals fall into four main categories for traders:

1. **Pre-Event Signal Detection**
2. **Supply/Demand Imbalance Discovery**
3. **Hidden Correlation/Market Inefficiency**
4. **Risk Assessment & Early Warning**

The most interesting opportunities might lie in combining signals across these categories. For example:

- Combining Pre-Event signals with Supply/Demand signals could help validate potential M&A targets by identifying companies with both executive movement patterns AND supply chain advantages.
- Mixing Hidden Correlation signals with Risk Assessment could help identify companies that appear stable on traditional metrics but show underlying stress in alternative data

What's particularly fascinating is how these categories often have different time horizons that can be used for cross-validation:

- Pre-Event signals tend to be shorter-term (days to weeks)
- Supply/Demand signals often play out over weeks to months
- Hidden Correlations might reveal longer-term structural opportunities
- Risk Assessment signals could provide both immediate and long-term insights

The best way to start is by creating a ‘goal’ for your AI assistant. Then work backwards. What kind of workflow is best for achieving that goal? Start with a manual workflow to pin down the process. I like to represent myself as a human-in-the-loop until the process is fully automated.

The key is to think of *AI agents* not as one giant black box, but as **modular and specialized** mini-systems that:

1. **Ingest** alternative or novel data sources.
2. **Transform** the data.
3. **Generate** actionable insights or signals.
4. **Explain** or provide rationales for their decisions.

I hope you enjoyed Part 2 of this podcast series. In Part 3, we’ll have a look at building automated trading strategies from the point of view of an agent. In particular, I want to know if it’s possible to put an intelligent agent *within* the command structure of our strategies.

These are truly exciting times!!

Stay tuned for these upcoming posts:

- February 3 - Podcast 3 - Using Agentic Frameworks in Automated Trading Part 3
- February 11 - Post: *A Framework for LLM Based Automated Trading Information Systems*
- February 19 - Post: *The Impact of A Digital Workforce On Assets & The Cost of Labor (tentative)*

#### Additional Q1 2025 Content

- Regular updates on Q1 2025 Forward Test (please make sure you’re signed up to receive chats from ATS for updates)
- Strategies 89 & 90 progress (including ML/continuous learning)
- Frequency optimization insights
- Incubator portfolio (targeted mid-February)
- A special announcement planned for March 5

Trading is a journey, not a destination.

If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).
