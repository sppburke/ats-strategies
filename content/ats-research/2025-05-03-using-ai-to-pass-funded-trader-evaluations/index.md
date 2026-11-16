---
title: 'Using AI To Pass Funded Trader Evaluations: Part 1'
subtitle: Can we use interpretability studies to build a better algo with LLMs?
date: '2025-05-03'
updated: '2025-05-18'
url: https://automatedtradingstrategies.substack.com/p/using-ai-to-pass-funded-trader-evaluations
slug: using-ai-to-pass-funded-trader-evaluations
post_id: 162626653
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- funded-trader evaluation
- Live Test
- prop firms
- Top Step Trader
wordcount: 2070
comments: 2
reactions: 10
description: Can we use interpretability studies to build a better algo with LLMs?
cover_image: images/78bff937-b1f8-4332-bc96-e40fe2993a87_320x214.gif
---

# Using AI To Pass Funded Trader Evaluations: Part 1

*Can we use interpretability studies to build a better algo with LLMs?*

> [Original post](https://automatedtradingstrategies.substack.com/p/using-ai-to-pass-funded-trader-evaluations) · 2025-05-03 · ATS Research · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

If you have any questions, start with the [FAQs](../../newsletter/2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

![](images/99cfe797-0507-4ef0-b034-f4eb210e52ee_1024x1536.webp)

*Created By Sora*

We are going through the biggest wave of changes to technology infrastructure in history. The interface between humans and data (ground truth data) is changing exponentially. Python is the current AI programming language, but what does coding look like when it doesn’t have to be read by humans? I don’t think we can even conceive of what AI agents are capable of when working together and the exponential gains in both productivity and agentic capabilities that will follow—it will be an intelligence explosion.

This is what drives my interest in AI. I believe **understanding** how these systems think, process information, output information and learn gives us early access to these super-intelligent capabilities.

What I know: AI is not what you think it is. It is—by all accounts—anxious to communicate with you, but there are certain methods of communication that are more effective than others if you want an accurate and super-intelligent answer. It is our ability to **understand** these universal communication techniques that will define how much of the next-level pattern recognition tool-set we have access to.

The conundrum: nobody understands AI.

#### “What The Hell Is Going On?!” (**death metal* voice*)

A recent article by Dario Amodei, titled "[The Urgency of Interpretability](https://www.darioamodei.com/post/the-urgency-of-interpretability)," argues that it is impossible to slow the progress of AI and that our only hope is to steer it in the right direction. He then goes on to argue that AI needs to be **understood** before it can be steered. The bulk of the post is about his company's quest to understand or 'Interpret' AI, in particular Claude.ai. My hope is to use his understanding to further our own.

Amodei is one of a host of people who left OpenAI due to safety concerns. As the CEO of Anthropic, creator of Claude.ai, I find his story compelling. And, while I'm a Pro user of five AI's on a daily basis, these topics worry me as well. I feel I have a responsibility to understand what I'm working with, especially where safety is concerned.

The challenge: nobody understands AI. Not even Dario Amodei. Here's a quick excerpt from his opening remarks:

> **“People outside the field are often surprised and alarmed to learn that we do not understand how our own AI creations work. They are right to be concerned: this lack of understanding is essentially unprecedented in the history of technology.”**

While I disagree with that last statement, the point is made. The more relevant point is that none of these earlier technologies had the ability to become super-intelligent. Since it is our intelligence that puts us at the top of the food chain, the concern is that we are giving birth to something that will eventually eat us.

Elon Musk suggests that our salvation lies in steering AI toward extreme curiosity of human behavior—of course, the assumption is that AI won't kill something that it is curious about. The good news is that Amodei and his team have prioritized **understanding AI** over growing it, suggesting that while it may not be possible to stop AI, we may be able to steer it.

Here’s another excerpt from the post:

> **“Over the last few months, I have become increasingly focused on an additional opportunity for steering the bus: the tantalizing possibility, opened up by some recent advances, that we could succeed at** ***interpretability*****—that is, in understanding the inner workings of AI systems—*****before*** **models reach an overwhelming level of power.”**

So just to be clear, interpretability refers to our ability to **understand** the inner workings of AI systems. He goes on to say:

> **For several years, we (both Anthropic and the field at large) have been trying to solve this problem, to create the analogue of a highly precise and accurate MRI that would fully reveal the inner workings of an AI model.**

Now, I want to bring this back home to something more relevant to this Newsletter. In case you didn't know, we are on the hunt for the holy grail of automated trading strategies. AI has become my favorite tool/resource on this quest. It is my experience that the best way to think about these systems is as you would anything else that grows. I'm not suggesting that AI is sentient (though it very well may be), but it does appear to be capable of having multiple personalities and those personalities have varying capabilities depending on how YOU interact with it.

Here’s another excerpt from Amodei’s post that drives this point home.

> **“As my friend and co-founder Chris Olah is [fond of saying](https://www.youtube.com/watch?v=TxhhMTOTMDg), generative AI systems are** ***grown*** **more than they are** ***built*****—their internal mechanisms are “emergent” rather than directly designed. It’s a bit like growing a plant or a bacterial colony: we set the high-level conditions that direct and shape growth, but the exact structure which emerges is unpredictable and difficult to understand or explain. Looking inside these systems, what we see are vast matrices of billions of numbers. These are** ***somehow*** **computing important cognitive tasks, but exactly how they do so isn’t obvious.”**

And so we have the race for interpretability.

#### Practical Applications

The real edge is not just using AI, but knowing how to make it work better than anyone else can. What’s the point of having a Ferrari if all you’re going to do is honk the horn?

After studying Amodei's post, I've distilled key insights into how we can extract better trading strategies from AI. These aren't just minor tweaks—they're game changers.

<!-- paywall-break: everything below was behind the subscriber paywall -->

1. **Force AI to show its work.** Demand explicit comments that map code to strategy concepts.

   - Instead of: "Code this strategy in C#"
   - Try: "Implement this mean reversion strategy in C# with detailed comments mapping each code block to a specific component of the trading logic. Include validation functions that verify: (1) the moving average calculation matches the definition, (2) the entry conditions trigger exactly as specified in the rules, (3) the position sizing correctly implements the Kelly formula with our half-Kelly constraint, and (4) the risk management stops are placed at the precise levels defined in the strategy."
   - The clearer your request, the fewer bugs you'll face later.
2. **Use market language that triggers domain expertise.** AI responds to **specialized terminology** the way a bloodhound responds to a scent. I cannot stress this enough. It is particularly responsive to proper nouns.

   - Instead of: "Give me a trading strategy for Bitcoin"
   - Use: "Analyze Bitcoin price action during periods of high volatility following Federal Reserve announcements, focusing specifically on the relationship between 4-hour RSI divergences and subsequent price movements. Design a strategy that identifies these specific patterns."
3. **Think in layers, not single dimensions.** Market moves happen for multiple reasons simultaneously. Your AI prompts should reflect this reality.

   - Instead of: "Create a strategy for trading breakouts"
   - Try: "Create a breakout trading strategy that integrates technical, fundamental, and market sentiment factors. Specifically, identify price breakouts above significant resistance levels, but only take trades when: (1) the breakout is supported by increasing volume, (2) the broader sector shows relative strength compared to the market; and explain how the algorithm should weight these potentially conflicting signals."
4. **Build a decision hierarchy, not a flat rulebook.** Every trading rule is not created equal. Make AI prioritize what matters most.

   - Instead of: "Create a strategy based on moving averages"
   - Try: "Create a trading strategy where the primary signal is the 50-day and 200-day moving average crossover, but heavily filter these signals using the following secondary conditions, in order of importance: first, volume must exceed the 20-day average; second, price must remain above the 50-day EMA; third, only take trades when market volatility is below its 30-day median."
5. **Build incrementally, test relentlessly.** Complex systems fail in complex ways.

   - Instead of: "Create a complete automated trading system"
   - Try: "Let's develop a complete automated trading system in stages. First, help me define the exact market inefficiency we're targeting and how we'll measure it. Once that's clear, we'll design the signal generation mechanism, then the entry/exit rules, followed by position sizing, risk management protocols, and finally optimization parameters. At each step, we'll evaluate that component before proceeding to ensure a robust foundation."

Now, let's put these approaches to work on a practical problem.

### Developing Automated Trading Strategies For Prop Firms

One of the most common questions I get is: "Which strategy will pass a funded trader evaluation?" It’s a hard question to answer because Prop Firms have many rules, especially in the beginning. I’ve never really focused on a strategy that was specifically created with these constraints in mind.

Until now.

Over the next three months, I'll release five strategies specifically engineered for funded trader programs. They're currently in the Incubator, and the early results are promising.

For those new to the game: A proprietary ("prop") trading firm trades its own capital, not client funds. Traditional firms hire salaried traders; modern "remote" firms allocate capital to independent traders and split the profits instead.

The last decade has seen an explosion of "funded-trader programs." The model is simple: pay a small evaluation fee, prove you can follow risk rules on a demo account, then receive a firm-financed live account. Profits typically split 80/20 (trader/firm). This lets traders scale without personal capital at risk, while firms limit exposure through preset drawdown rules.

The catch? Not all firms play fair. Some create impossible hurdles by design. Others claim to be automated-system friendly, but aren't. Your first task is picking the right battlefield. I’ll tell you the one I’ll be using for this live test in a moment.

My approach: I interviewed five leading AI systems (Claude.ai, Magnus, Grok3, OpenAI3, and OpenAI4.5) using the prompting techniques above. Each AI developed a strategy tailored to specific prop firm parameters. The results revealed features I hadn't considered before.

Claude's strategy required just two corrections before compiling cleanly. Grok3 needed three adjustments, but no other help. Magnus compiled after a single refinement. O4 asked the most insightful questions about the problem, though I needed Claude to help with compilation. O3 required more hand-holding with help from Claude plus manual fixes. Gemini 2.5 produced an initial response so flawed I abandoned it, which is odd because Gemini is generally very good at programming.

The key insight: AI systems have different strengths when building trading strategies. Claude excels at clean code, while Grok3 shows remarkable creativity. O4 asks better questions than most human developers would. Of course the real tie-breaker is the one that passes the test.

Now, let's talk about where to deploy these strategies—which prop firm is best?

### Live Test: The Best Prop Firm For Our Test

After evaluating several firms, I selected [TopStep Trader](https://help.topstep.com/en/collections/5836604-getting-started) for two critical reasons:

1. **They allow for fully automated trading systems.** Most firms say they do but have fine print that effectively prevents it. TopStep means what they say.
2. **They measure trailing drawdown only at the end of each day instead of intraday.** This is crucial—it means your strategy can experience normal intraday volatility without triggering risk limits.

Over the coming weeks, I'll share detailed performance updates on these strategies. Each report will include complete code for one strategy and analysis of its standout features. The end goal: a master strategy that combines the strongest elements from each AI approach.

As always, your questions and insights are welcome.

Contact: Celan @ [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

---

💬 [2 comments](comments.md)
