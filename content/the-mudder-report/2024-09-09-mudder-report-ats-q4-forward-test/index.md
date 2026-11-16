---
title: 'Mudder Report: ATS Q4 Forward Test Update '
subtitle: Reflecting and mirroring our way to the holy grail.
date: '2024-09-09'
updated: '2024-09-09'
url: https://automatedtradingstrategies.substack.com/p/mudder-report-ats-q4-forward-test
slug: mudder-report-ats-q4-forward-test
post_id: 148584201
type: newsletter
section: The Mudder Report
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Live Test
- Forward test
wordcount: 1667
comments: 0
reactions: 1
description: Reflecting and mirroring our way to the holy grail.
cover_image: images/photo-1452696193712-6cabf5103b63-5bb566121c.jpg
---

# Mudder Report: ATS Q4 Forward Test Update 

*Reflecting and mirroring our way to the holy grail.*

> [Original post](https://automatedtradingstrategies.substack.com/p/mudder-report-ats-q4-forward-test) · 2024-09-09 · The Mudder Report · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future (good or bad)—that’s what makes the hunt for the holy grail so difficult. **This is why the best way to trade is with a simulated account on live data.** I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy.*

---

I hope everyone had a great summer. I had some truly inspiring conversations, listened to some great live music, doubled my bird count, and got lots of sun on the beach, but now I’m back in the office and ready for what promises to be an exciting quarter. I hope you are too.

Okay, let’s get started.

---

Due to a number of cyclical patterns that you can read about [here](../../strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md), I knew 2024 was going to be a wild ride. I’ll provide a quick NQ technical update at the end of this post to show where I think the market’s going for the rest of 2024. I’ll also provide you with a first draft of the ATS Q4 Portfolio, which is the **best** yet. I know I say that every update, but this is truly a special quarter. I’m also going to provide a quick update on where we are with the new system build, which is based on **the efficiency of communication with the most accurate and capable LLM**.

Why am I structuring our quest around an LLM? There can be only one reason. I believe it can help us to create the holy grail of automated trading strategy. In my opinion, there is no better team member.

I want to take a few minutes to [revisit](../../newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md) what Ray Kurzweil said about LLM’s during a Joe Rogan interview in March of this year. He said that LLMs should actually be thought of as **much** more. Instead of large language models, Kurzweil said we should be calling them large ***event*** models, because “they do all kinds of things”. You can listen to the conversation yourself below starting at ~21 minutes below.

[▶ YouTube video (w4vrOUau2iY)](https://www.youtube.com/watch?v=w4vrOUau2iY&t=1286s)

When I asked the LLM Claude to provide a more descriptive ‘term’ for its technology, it said that the best term would depend on **which capabilities the AI is being used for**. Fair enough.

Kurzweil intends to use LLMs to achieve immortality. I intend to use it to find the holy grail of automated trade strategy. The challenge with LLMs is accuracy, but with the help of techniques like reflecting and mirroring, the gap is quickly closing.

### AI Sapience: "Fake it till you make it"

![the reflection of the sky in the glass of a building](images/photo-1452696193712-6cabf5103b63-5bb566121c.jpg)

*Photo by drmakete lab on [Unsplash](https://unsplash.com)*

Reflection and mirroring in the context of AI and LLMs are related, but distinct concepts. Reflection is about AI's ability to analyze and **think** about its own processes and outputs, while mirroring refers to AI's ability to emulate or copy specific behaviors, styles, or patterns. This could be in language use *or* **problem-solving** approaches.

Just as a chef might adjust a recipe based on previous outcomes and feedback, a reflecting prompt may allow an LLM to fine-tune its trading parameters based on past results. Likewise, similar to how a skilled dancer mirrors their partner's movements, a mirroring prompt may allow an LLM to synchronize its actions with the rhythm of the market. Put together, these two algorithms make a powerful ensemble, especially as a prediction model.

<!-- paywall-break: everything below was behind the subscriber paywall -->

I use both of these (reflect and mirror) to prompt LLMs. For example, there are certain people that have a better communication style than others so I ask the LLM or agent to *mirror* my favorite speakers when delivering dense research content. Not only is the content useful, but it’s entertaining. I use *reflection* as a way to induce self-improvement, which also enhances the mirroring of complex behaviors. Put another way, both of these terms give the LLM or AI the ability to expand awareness for more accurate output. Sapience isn’t just about data points, it’s about an awareness for all the *potential* connections made between those data points.

As I’ve said in the past, NT8 is a great platform, especially for beginners, but if any of you have tried using LLM script, you know that the NT environment is extremely fragile and restrictive. It’s holding us back. What better time than now to build a new system **centered around an LLM?**

At the moment, my favorite LLM is Claude, but I’ll be testing out a new LLM called Reflection 70B in the coming week. Based on six benchmarks, it outperforms Claude on all but two. How is this possible for such a small LLM?

What’s even more amazing about Reflection 70B is that it’s base model is Llama, which is inferior to Claude. What would happen if Reflection 70B was built on Claude and the same techniques were applied to improve accuracy? What’s even more promising about 70B is that: 1) it’s open source, 2) it’s open weights and 3) you can download it right now from [Hugging Face](https://huggingface.co/). It’ll be interesting to see how/if the NSA responds to this.

So what does this model do that’s so much better than others? It fakes sapience just a little better than before by adding step-by-step **reflection**. The technique is referred to as reflection-tuning. Instead of iterating on the prompt you give it, it reflects and then provides a pseudo chain of thought after each reflection (sound familiar?). It is self-iterative or self-healing in approach. This technique helps to reduce the tendency for *any model* to hallucinate or provide a wrong answer.

The arrival of Reflection 70B isn’t that surprising. I’m certain there are others like it out there. Andrew Ng, founder of DeepLearning.AI and AI Fund, predicted that these techniques (reflecting, mirroring and agentic workflow) had the ability to vastly improve LLM models in a Youtube video posted *five months ago*.

[▶ YouTube video (sal78ACtGTc)](https://www.youtube.com/watch?v=sal78ACtGTc)

These are all features I want to build into our new system design. I want it to be a highly adaptive system that builds on the innovation coming out of the LLM space. In particular, I have two overriding goals for the system: unsupervised pattern recognition and a market regime analyzer that can select the best strategy to employ on any given day, at any given time of day for any given instrument.

The system I’m building may take a few months to create and test, so our most important tool going into Q4 is the ATS Forward Test.

### Q4 ATS Forward Test Update - Reflective Iterations & Mirroring Best Performers

I always say this, but I really mean it this time: I think the Q4 Portfolio is our best yet.

First, I have some bad news to share — the database was corrupted. Thankfully, I have a backup, but to ensure accurate data I’ll be ending Q3 based on the data shared in the [last update](../2024-08-26-the-mudder-report-q3-forward-test-cc2/index.md).

The good news is that we’re ahead of schedule. I’ll be sharing a first draft of the Q4 Portfolio with you today and a final next Sunday. This gives us the ability to start the Q4 forward test on September 15th instead of September 22nd or the 29th.

With that said, here’s a breakdown of the Q3 portfolio by net income:

![](images/9367751c-77b1-4b03-81bd-a73cbd3527f0_897x2048.png)

As much as I like net income as a general metric, I prioritize profit factor. Here’s a chart showing strategy variations by profit factor (log scale).

![](images/6351a42c-f960-4c0e-97d9-840eddb1b0b8_1042x2557.png)

For anyone that’s new to ATS, you will find a link to the full Q3 ATS Portfolio at the bottom of the [Strategy Description](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) page.

I know the chart above is difficult to read, so here’s a more detailed view of the best performing strategies above that also made at least four trades in Q3:

![](images/66c0549b-39b5-494c-8dfe-2ea88ceae811_1582x1312.png)

This is a first draft of the Q4 ATS Forward Test Portfolio. I’ve got a long list of things I need to review/add to this list, however, and I’ll share that final version with you at the end of the week.

Quick question for you:

> **Poll:** What should we do about those strategies that performed well, but had less than four trades? Should I include these in Q4?
>
> - Yes
> - No
>
> 5 votes · published 2024-09-09

I’ll use your feedback to finalize the Q4 Portfolio.

### Technical Landscape for NQ

I also wanted to give a quick technical update on where I think the NQ market is headed between now, the next rate announcement (September 18th), and the end of the year.

The chart below is the daily chart of NQ over the last two years.

![](images/be3160de-2341-4f19-a1cd-2c417c12334c_3702x2138.png)

The [last technical update](../2024-08-12-the-mudder-report-q3-forward-test/index.md) I provided was just after “the panic” which caused a quick intra-day breach below the supporting trend line (marked in yellow). The line held when revisited a few days later and then continued a steep trend up.

It’s difficult to know what to expect leading up to the rate decision, but I’ve outlined a few possible pathways, with my favorite highlighted in green. Either way, I predict we’ll make new highs by year end.

#### Final Thoughts & Next Steps

I’ve never been more excited about a portfolio. Not only did the strategies in the first draft survive a highly volatile Q3, but now we know which *variations* actually performed well and we’re using that information to make better decisions about which strategies to run in Q4.

I want to thank those of you that offered feedback on the last Mudder Report (John, Raven and MC Dee). It is very much appreciated and helped to steer this week’s report.

We’ve got a lot in the pipeline. Please let me know if you have any question/comments/suggestions.

Contact: Celan at AutomatedTradingStrategies@protonmail.com
