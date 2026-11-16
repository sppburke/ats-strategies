---
title: 'Automated Trading Strategy 75: The Genetic Algorithm '
subtitle: Part 2
date: '2023-11-18'
updated: '2023-11-21'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-75-the
slug: automated-trading-strategy-75-the
post_id: 138889033
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
tags:
- Generative AI
- ai
strategies:
- '75'
wordcount: 2623
comments: 0
reactions: 2
description: Part 2
cover_image: images/photo-1531956656798-56686eeef3d4-b2200ef317.jpg
---

# Automated Trading Strategy 75: The Genetic Algorithm 

*Part 2*

> [Original post](https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-75-the) · 2023-11-18 · Newsletter · paid subscribers

***Important:** There is no guarantee that these strategies will have the same performance in the future. I use [backtests](https://www.investopedia.com/terms/b/backtesting.asp) to compare historical strategy performance. Backtests are based on historical data, **not real-time data** so the results shared are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** I recommend using these strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

Our goal is to find the holy grail of automated trade strategy. We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for the most recent performance chart and links to all strategies. For answers to some FAQs, click [here](../2022-05-26-frequently-asked-questions/index.md).

This is Part 2 in a two part post for Automated Trading Strategy 75. Click [here](../2023-11-16-automated-trading-strategy-75-development/index.md) to read Part 1. In Part I we revisited Ninjatrader’s Generative AI model (AG). In Part 2, we’re going to look at the Genetic Optimization (GO) model. Both are powered by a genetic algorithm.

In Part I, I gave you 9 more strategies created by AG. We also looked at the code behind the best performing AI Generated Strategy in the forward test.

In Part II, I’m going to give you a framework for how to achieve the best results with the GO. We’ll also look at the results of 27 tests and the impact changes in GO properties have on strategy performance.

Let’s get started.

> "… if you gaze for long into an abyss, the abyss gazes also into you."
>
> - Nietzsche
>
> (*[Beyond Good and Evil: Prelude to a Philosophy of the Future](https://en.wikisource.org/wiki/Beyond_Good_and_Evil/Chapter_IV)* [(1886), Chapter IV. Apophthegms and Interludes, §146](https://en.wikisource.org/wiki/Beyond_Good_and_Evil/Chapter_IV)).

I love birds, especially a certain subgroup within the birds of paradise. Described as “truly bizarre”, this is a group that has distinguished itself. From an incredibly talented Black Sicklebill, to the painstaking perfectionism of a certain Western Peroquia, these birds are absolutely **obsessed** and they have become famous for it. Studied both by humans and other birds, these birds are obsessed with flair, pomp, and the manipulation of one’s environment to attract a mate.

This is my favorite bird. He is a Western Peroquia. Other male birds try to emulate him, but can’t. He has become a legend.

[▶ YouTube video (rX40mBb8bkU)](https://www.youtube.com/watch?v=rX40mBb8bkU&t=71s)

As interesting as Darwin’s theory of evolution is, it is limited (by his own admission). No doubt, in a world of lack, the finch that develops a longer beak will survive, but what about the bird that lives in a world of abundance? In order to procreate, this bird must *obsess* over the mating dance. It could be explained in many ways, but ultimately, I believe it is the *ability to obsess* that gives these birds an evolutionary advantage.

I suppose we aren’t that different from birds. Pythagoras wasn’t just a philosopher and math genius, he had OCD and an irrational fear of fava beans. Napoleon’s obsession with licorice turned his teeth black. Christian VII of Denmark’s obsession with his own penis is said to be the reason he wasn’t allowed to wield any real power.

Good or bad, we all tend to develop these obsessions over one thing or another. I believe we have our ancestors to blame. And when I say ancestors, I refer to a group of hominids that found their way to hold the title of modern day Homo Sapien. From the Neanderthals of Wales, to the Denisovans of Siberia, to the hobbits on the Island of Flores, and the giants (X lineage) of West Virginia, all had unique and distinct adaptations to the environment, but they are no longer here. All people living today belong to the species Homo Sapiens.

Why is that?

One could say “coincidence”. Others believe in intelligent design or some hybrid thereof. Idiots like myself may even try to develop a theory about the evolutionary processes behind such a large scale extinction.

Here’s my theory: we are the descendants of the most obsessed, and the most compulsive. According to twin studies, about 45%–65% of OCD symptoms can be attributed to genetic factors. While it has been proven that [OCD is not associated with a higher IQ](https://neurosciencenews.com/ocd-intelligence-myth-7517/), a myth popularized by Sigmund Freud, there’s a reason the myth exists in the first place.

We come from hominids that **obsessed** over land, resources, revenge, power and physical differences. It is in our shared mythology as the villain always becomes obsessed with the hero and vice versa. So if two hominids lived on a mountain 300,000 years ago, chances are it was the Homo Sapien that stayed up at night plotting ways to take the land away from the weird looking guy on the other side of the mountain.

Modern day Homo Sapiens are equally obsessed. I believe we beat out all other hominids because of our ability to ‘obsess’, and I wonder if the transhumans of the future will suffer the same fate to some form of obsessed artificial intelligence that views modern day Homo Sapiens as the weirdos on the other side of the mountain, but where did this “obsessive” trait come from?

It could have always been there—dormant— just waiting to be activated. It could be a slight mutation that literally [changed the shape of DNA](https://www.nature.com/articles/s41586-023-06229-8). Perhaps this mutation unleashed the first obsessive/compulsive gene in modern day Homo Sapiens and the rest is history. Who can beat the man or woman that is obsessed with a thing?

Why do I bring any of this up? Ninjatrader has created two different tools to help with ***our*** obsession for finding “the holy grail of automated trading strategies” and they both operate off of a [genetic algorithm](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?ai-generate.htm). I’m hoping that by connecting and extending the genetic metaphor to our own evolutionary superiority, it might help to make its properties more tangible and easier to digest.

I’m also hoping that we can help Ninjatrader’s AI Generate to evolve by giving it the ability to add mutation and crossover properties to its capabilities. These properties are already available in the Genetic Optimization (GO) so it shouldn’t be too hard to add these properties to the generative tool (AG) as well. I’ve already asked Ninjatrader to do this, but would appreciate your help in making this a reality. You can add your vote by making a comment [here](https://forum.ninjatrader.com/forum/suggestions-and-feedback/suggestions-and-feedback-aa/1278340-add-crossover-mutation-features-to-ai-generate).

Now, let’s discuss the genetic algorithm.

### What Is A Genetic Algorithm

![white plastic wire puzzle with black background](images/photo-1531956656798-56686eeef3d4-b2200ef317.jpg)

*Photo by [Photoholgic](https://unsplash.com/@photoholgic) on [Unsplash](https://unsplash.com)*

> Mutation is the engine of evolution in that it generates the genetic variation on which the evolutionary process depends. To understand the evolutionary process we must therefore characterize the rates and patterns of mutation.
>
> -[Ruth Hershberg](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4563715/)

Nature is an amazing model so I love that Ninjatrader used a genetic algorithm to fuel both the generative AI tool “AG” as well as the genetic optimizer “GO”, but the tools can be difficult to learn. I hope this post gives you the ability to leapfrog over some of this confusion. Let’s start by learning more about the genetic algorithm.

To learn more about what a genetic algorithm is, I recommend reading the paper: [Using Genetic Algorithms to Find Technical Trading Rules](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9320.pdf). The paper was published some time ago, but it provides a good foundation.

Before getting into each property, let’s talk a bit more about what the genetic algorithm is supposed to do. Here’s an excerpt from [Ninjatrader](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?ai-generate.htm):

> The general idea of how the GA solves an optimization problem is analogous to the concept of how evolution via natural selection adapts a species to the environment. In biology, only the strongest individuals will be able to reproduce and pass on their superior genes to the next generation. Assuming each generation can only pass on the strongest genes, after several iterations we would be left with the optimal attributes for the environment. Through this same mechanism, the GA will test a random preset of your parameters. Through multiple generations of testing, the parameters will zero in on an optimum solution.

This is a basic use of the “survival of the fittest” mentality when applied to generative processes used by AI Generate, but it lacks mutation, which could be the literal ‘spark’ behind modern day Homo Sapien’s evolutionary superiority.

Crossover rate is the property that allows the GO to “create” mutations, a property that does not exist in AI Generate. Here’s Ninjatrader’s description:

> Crossover is the process in generating offspring that are not 100% identical to their parents. It is done by taking half of the parameter settings from parent A and mixing it with the other half from parent B. Crossover allows GA to test different combinations of parameters and hone in on the optimal solution. Crossover alone however will eventually yield identical offsprings in the population through several generations and so through mutation, some random parameter settings will be interjected in a few of the offsprings to allow for an adaptive quality to the algorithm.

In order to use the GO you also need to understand the Properties , which are shown below:

![StrategyAnalyzer_Optimization_GOParams](images/81d794eb-ff90-43a3-9dcf-b73e837ea6cc_335x365.png "StrategyAnalyzer_Optimization_GOParams")

This is a fascinating model, but there are so many inputs that it’s a bit overwhelming. Let’s start by understanding how to make sense of each input.

In the picture above, the generation size is 25, which means each generation has 25 children. There are also 5 generations. The generation size is the number of combinations to test in each generation.

The convergence threshold refers to the number of duplicate children in one generation, so a threshold of 20 means that if 20 of the 25 children are duplicates that have already been tested, then the optimization will be terminated. This impacts model efficiency more so than function.

There are two ways that a generation of offspring can be created: randomly and

<!-- paywall-break: everything below was behind the subscriber paywall -->

combining parent parameters. Crossover rate is the percentage you want the model to use from a combination of parental DNA over randomly generated DNA. I’m thinking this is a bit like deciding on the level of interbreeding. My guess is that strategies optimized with a lower crossover rate will produce better results, but crossover is required in order to have mutations, at least in this model.

Now, the mutation feature is perhaps the most interesting. Mutations can be good or bad. They can be strong or weak. To be clear, only crossover offspring contain mutated parameters. The mutation rate is the probability that a crossover offspring will have mutated parameters. The mutation strength is the maximum variance that a mutation value is allowed to have or be changed. The greater the variance, the stronger the mutation. I suspect strong mutations (greater than 50) don’t perform as well.

So what?

None of this means anything if it’s not useful, so we’re going to see how changing each one of these properties in various tests plays out. We’re going to do this with one of my favorite templates which you can access through [Strategy 68](../../strategy-descriptions/2023-06-15-automated-trading-strategy-68/index.md). This template gives users the ability to optimize by day of week, which is a very powerful tool. It also gives you the ability to conduct an optimization based on time period, stop loss, take profit, and contract size as a function of minimum net profit.

Strategy 68 applies the template to Strategy 2, but the template can be applied to any strategy. However, due to the limitations of the optimization (and my computer), we’ve been limited on the number of parameters we can test. In other words, it takes too long to run an optimization based on this much data. For example, here’s a screenshot of all the parameter settings we can optimize in Strategy 68:

![](images/01479ba6-c1c7-4bba-9fed-5dd777c6b172_781x3456.png)

When I try to run a default optimization based on all of the parameters above I get the following iteration schedule:

![](images/8267ee9d-528e-4a00-99ca-069ef6a7f80f_713x254.png)

There are over 888 million permutations so I am forced to abort. However, if we use the genetic optimization (toggle the Optimizer to Genetic rather than Default in Settings), we can run an optimization on all of these parameters in less than 5 minutes.

The question is, what is the impact of each property on the optimization?

Here’s an overview of the impact of changes to each property on the data series, profit factor, trade count and net profit based on a one year optimization. The only changes made to the model are the properties in the genetic algorithm. In other words, the parameters stay the same for each test, and yet we have quite a range of output based on changes made to the properties in the genetic algorithm.

- Data series range: 28 to 58 minutes
- Profit factor: 1.49 to 99
- Trade count: 18 to 216
- Net profit: $29K to $391K

Which variation yields the best results?

![](images/3182b750-38e3-4227-83d3-c7eee2737f1c_3731x606.png)

Tests highlighted in yellow performed better than others.

At first glance, I would say that the larger the generation size and the number of generations, the better the results. The same is true of reset size, and to a certain extent mutation rate, as long as the crossover rate remains low. The mutation strength and stability size appear to have less impact on the results. The best performing variations seem to do well with a:

- Crossover rate < 20
- Generation size > 80
- Generations greater than or equal to 50.

Interestingly, it would appear that a higher mutation rate increases net profit and the number of trade opportunities, but lowers profit factor. In general, a higher mutation rate is effective, but only with a relatively low crossover rate and a ‘weak’ mutation.

Keep in mind, the parameters stayed the same for each test. One thing I’m not showing, because it’s just too much information, is the output for each parameter. In other words, each of the tests above has an optimized stop loss, take profit, and day of week to trade on.

This is just a framework for how one might formulate a test around these properties to develop a sense for how the genetic algorithm can help you in the hunt, but it also illustrates how varied the results can be and shows that certain data series appear to be stronger than others like 44, 48, 54, and 57 minutes.

### Next Steps

What I’ve just shown you is only available in the Genetic Optimization. That is, the Properties in the genetic algorithm are only available for use with the optimization model, not the generative AI model (AI Generate). While the generative model uses the genetic algorithm, it does not allow for the use of variable inputs like crossover, mutation and stability rate. It may not be a possibility, but based on the output received in the optimization model, I believe adding these properties to the generative model could unleash some very interesting results. If you agree, please add your vote for the addition of these properties to AI Generate as well. You can add your vote by making a comment [here](https://forum.ninjatrader.com/forum/suggestions-and-feedback/suggestions-and-feedback-aa/1278340-add-crossover-mutation-features-to-ai-generate).

I realize this topic is a bit left field for some, but it’s been a long time coming. Don’t fret—we’ve still got a lot on deck in November:

- New HWR strategy
- Forward test update
- Help For Those Trying To Become a Funded Trader: My pro tips on how to pass an evaluation.
- Starting November 27 we’ll be running Strategy X on a $100K evaluation to see how it performs. The initial test failed due to a technical issue and Thanksgiving week is a bad week to start a strategy. In other news, Strategy X finally had a bad day on Wednesday, breaking the winning streak. That said, it still had a positive week.

The hunt continues…

Please let me know if you have any questions/comments/suggestions. In particular, if you feel like there’s a particular subject/indicator/topic you would like to see covered.

AutomatedTradingStrategies@protonmail.com
