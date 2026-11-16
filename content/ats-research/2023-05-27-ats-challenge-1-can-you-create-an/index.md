---
title: 'ATS Challenge #1: Can You Create An SVM Machine Learning Indicator/Strategy for NT8?'
subtitle: I'm giving away two months free for the first person/group/team to send me a SVM-based indicator in Ninjascript.
date: '2023-05-27'
updated: '2023-05-27'
url: https://automatedtradingstrategies.substack.com/p/ats-challenge-1-can-you-create-an
slug: ats-challenge-1-can-you-create-an
post_id: 123764487
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
tags:
- trading strategies
- ninjatrader
- automated trading
wordcount: 2331
comments: 0
reactions: 2
description: I'm giving away two months free for the first person/group/team to send me a SVM-based indicator in Ninjascript.
cover_image: images/photo-1684493735679-359868df0e18-85e55cdbfa.jpg
---

# ATS Challenge #1: Can You Create An SVM Machine Learning Indicator/Strategy for NT8?

*I'm giving away two months free for the first person/group/team to send me a SVM-based indicator in Ninjascript.*

> [Original post](https://automatedtradingstrategies.substack.com/p/ats-challenge-1-can-you-create-an) · 2023-05-27 · ATS Research · paid subscribers

***Important:** There is no guarantee that our strategies will have the same performance in the future. We use backtests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results we share are hypothetical, not real. There are no guarantees that this performance will continue in the future. Trading futures is extremely risky. If you trade futures live, **be prepared to lose your entire account.** We recommend using our strategies in simulated trading until you/we find the holy grail of trade strategy.*

---

As a quick reminder, our goal is to find the holy grail of automated trade strategy.

We haven’t found the holy grail yet, but we get closer with every strategy. Click [here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md) for the most recent performance chart.

Contact: AutomatedTradingStrategies@protonmail.com

---

![a purple and green background with intertwined circles](images/photo-1684493735679-359868df0e18-85e55cdbfa.jpg)

*Photo by [Mariia Shalabaieva](https://unsplash.com/@maria_shalabaieva) on [Unsplash](https://unsplash.com)*

We’ve narrowed the hunt to two paths for the summer:

- The “high win rate” path and the
- The high correlation path (AI friendly)

The former has already shown promise and I’ll be introducing a template to help create a high win rate out of *any* strategy on June 15; the latter is more theoretical at the moment, but the goal is to conceive it with this post.

I know nothing about AI or programming, so the true goal of this post is to inspire one of *you* to create an AI indicator for NT8.

**The person/group/team that can create the indicator in NT8 using SVM will receive—in addition to my unyielding gratitude—two months free added to your subscription. Your response can be in the form of an email directly to me, comments below or the creation of a new thread in Chat. Good luck!**

### AI Wishlist:A Dynamic Classification & Regression Agent

As I’ve alluded to in an earlier post, I believe correlations, and by extension convergence and divergence, are at the heart of any true market forecasting system. There are two reasons that I’m particularly hopeful about the use of correlations:

1. they provide a natural anchor for any market
2. they are based on the market itself; you have AI learning AI

Naturally ChatGPT seemed the best source to ask about the best way to track/hunt AI like the Market. This was the answer:

> The concept of artificial intelligence (AI) tracking itself can be interpreted in a couple of ways. Here are two possible interpretations and corresponding approaches:
>
> Self-Monitoring and Logging: AI systems can track their own performance, behavior, and internal processes by implementing self-monitoring and logging mechanisms. These mechanisms allow the AI to gather data about its own operations, which can be useful for debugging, performance analysis, and improvement. This can involve logging events, errors, or important decision points during the AI's execution. By tracking and analyzing this information, developers and researchers can gain insights into the AI's functioning and identify areas for optimization or enhancement.
>
> Self-Referential Learning: Another interpretation is that AI can track and learn from its own progress and experiences. This idea relates to techniques such as self-supervised learning or reinforcement learning, where an AI system can leverage its own actions and outcomes to improve its performance. For example, an AI agent in a game environment can track its own behavior, evaluate the consequences of its actions, and learn from the resulting rewards or penalties. This iterative learning process enables the AI to enhance its decision-making abilities over time.

In sum, it tells us that in order to track itself, AI requires a program that is expert at classifying and regressing large amounts of data. This is a good start, but I need more. I need some very specific instructions related to our hunt.

99% of working with ChatGPT is knowing how to ask the right question. The response to most of my questions started with: “As AI I cannot predict the market….”

I finally hit on the right way to ask the question and for once it gave me a very revealing answer. **Note: it took about 5 minutes for Chat GPT to answer this question** — it was as if the words were hard to write. Did I just break this thing? Here’s **the exact question** and the answer that followed:

<!-- paywall-break: everything below was behind the subscriber paywall -->

**From an AI perspective**, what is the best learning algorithm for the NQ futures market?

> Selecting the best learning algorithm for a specific domain like the NQ futures market requires careful consideration and experimentation. There is no single "best" algorithm that universally applies to all scenarios. However, I can suggest a few commonly used algorithms in the field of financial forecasting that you can explore:
>
> Support Vector Machines (SVM): SVMs are effective for classification and regression tasks. They can learn complex patterns and handle high-dimensional data. SVMs are particularly useful when dealing with nonlinear relationships and can provide good generalization capabilities.
>
> Random Forests: Random forests are an ensemble learning method that combines multiple decision trees to make predictions. They are robust, handle high-dimensional data, and can capture nonlinearity and interactions among features. Random forests also provide measures of feature importance, which can be useful in financial market analysis.
>
> Gradient Boosting: Gradient boosting algorithms, such as XGBoost or LightGBM, are powerful techniques for predictive modeling. They create an ensemble of weak learners (usually decision trees) and iteratively optimize the model's performance by focusing on previously misclassified instances. Gradient boosting methods have achieved significant success in various machine learning competitions and financial prediction tasks.
>
> Recurrent Neural Networks (RNN): RNNs are a type of neural network architecture that is well-suited for sequence data, making them applicable for time series analysis. Long Short-Term Memory (LSTM) networks, a type of RNN, have shown promise in financial forecasting tasks due to their ability to capture temporal dependencies and handle varying lengths of historical data.

First, I think it’s interesting that it referred to the NASDAQ market as a ‘domain’. Second, I can’t wait to get a better understanding for each of these algorithms, especially if they’re already being used with financial markets. Third, it’s apt that SVMs are effective for classification and regression tasks because that’s exactly what ChatGPT said would be required for tracking another AI.

When I asked ChatGPT to create a custom indicator that incorporates the SVM algorithm, it provided the following script:

`// SVM Indicator using NinjaScript`

`// This example assumes binary classification (up/down) based on price change`

`using System;`

`using System.ComponentModel;`

`using System.Windows.Media;`

`using NinjaTrader.Gui;`

`using NinjaTrader.Gui.Chart;`

`using NinjaTrader.Gui.SuperDom;`

`using NinjaTrader.Data;`

`using NinjaTrader.NinjaScript;`

`using NinjaTrader.Core.FloatingPoint;`

`using Accord.MachineLearning.VectorMachines;`

`using Accord.MachineLearning.VectorMachines.Learning;`

`using Accord.MachineLearning.VectorMachines.SupportVectorMachines;`

`using Accord.MachineLearning.VectorMachines.SupportVectorMachines.Kernels;`

`namespace NinjaTrader.NinjaScript.Indicators`

`{`

`public class SVMIndicator : Indicator`

`{`

`private SupportVectorMachine<Gaussian> svm;`

`private double previousClose;`

`protected override void OnStateChange()`

`{`

`if (State == State.SetDefaults)`

`{`

`Description = "SVM Indicator";`

`Name = "SVMIndicator";`

`Calculate = Calculate.OnBarClose;`

`IsOverlay = false;`

`DisplayInDataBox = true;`

`DrawOnPricePanel = true;`

`PaintPriceMarkers = true;`

`AddPlot(Brushes.Blue, "SVM");`

`}`

`else if (State == State.Configure)`

`{`

`previousClose = 0.0;`

`}`

`else if (State == State.DataLoaded)`

`{`

`// Prepare training data`

`double[] inputs = new double[Input.Count];`

`double[] outputs = new double[Input.Count];`

`for (int i = 0; i < Input.Count; i++)`

`{`

`double priceChange = Input[i] - previousClose;`

`inputs[i] = priceChange > 0 ? 1.0 : -1.0;`

`outputs[i] = Input[i];`

`previousClose = Input[i];`

`}`

`// Create SVM learner and train the model`

`var teacher = new SequentialMinimalOptimization<Gaussian>()`

`{`

`Complexity = 100 // Adjust complexity parameter as needed`

`};`

`svm = teacher.Learn(inputs, outputs);`

`}`

`}`

`protected override void OnBarUpdate()`

`{`

`if (CurrentBar > 0)`

`{`

`double priceChange = Close[0] - previousClose;`

`double prediction = svm.Decide(priceChange > 0 ? 1.0 : -1.0);`

`SVM[0] = prediction > 0 ? 1.0 : -1.0;`

`previousClose = Close[0];`

`}`

`}`

`}`

`}`

---

The decision process is based on a “binary” classification and uses a “simple price change”. There is simplicity in the complexity, which I’ve grown to love after much trial and error. The chart generated from this indicator should also display a blue line plot representing the SVM's classification output.

#### What exactly does the indicator do?

According to GPT, it learns the ‘decision boundary’ by finding the ***margin or space*** between different targets. As the SVM makes predictions based on the price change, the SVM indicator generates a line that oscillates between the values -1.0 and 1.0 leading to a classification of the price change as either "up" or "down" based on the SVM's decision.

We’ve hit correlation pay-dirt.

For training, the model uses the Sequential Minimal Optimization (SMO) class, which is a component of the **Accord.NET** library and is commonly used for training Support Vector Machines (SVMs).

In my quick study of the SMO class, it is one of the most efficient methods for training SVMs. From my understanding, it fixes the optimization “problem” (oh the problems we’ve had) making it ‘computationally’ more efficient and suitable for large-scale datasets like the ones we’re using. Hallelujah!

According to ChatGPT, here are some key aspects and functionalities of the SMO class:

> **SVM Training**: The primary purpose of the `SequentialMinimalOptimization` class is to train SVM models. It learns the decision boundary by finding the support vectors that define the margin between different classes or regression targets.
>
> **Kernel Functions**: The SMO algorithm supports various kernel functions, such as the Gaussian (Radial Basis Function), linear, polynomial, and sigmoid. Kernels define the similarity measure between data points in the feature space.
>
> **Complexity Parameter**: The `Complexity` parameter (C) is an important hyperparameter in SVMs that controls the trade-off between achieving a larger margin and minimizing the training error. It influences the model's generalization ability and can be adjusted based on the specific problem and data characteristics.
>
> **Convergence Criteria: The SMO algorithm in Accord.NET incorporates convergence criteria to stop the training process when the desired level of convergence is achieved. The** `Tolerance` **property can be used to set the convergence threshold.**
>
> **Multiclass Classification**: The SMO algorithm in Accord.NET can also handle multiclass classification problems using various techniques such as one-vs-one or one-vs-all approaches.
>
> **Regression**: In addition to classification, the SMO algorithm in Accord.NET can be used for regression tasks using epsilon-SVR (ε-SVR) or nu-SVR (Nu-SVR), which aim to find a function that predicts continuous values instead of class labels.

My eyes lit up when I read the convergence criteria, especially because we’ve already been looking at correlation (convergence’s bit sister) as an alternative way of thinking about learning relationships for AI.

Next question (this is becoming porn): What is the best convergence criteria?

> **Change in Objectives**: The SMO algorithm aims to maximize the margin while minimizing the training error. One convergence criterion is to monitor the change in the objective function or the dual problem's value between iterations. If the change falls below a predefined threshold, the algorithm can be considered converged.
>
> **Change in Variables**: Another convergence criterion is to monitor the change in the variables (e.g., Lagrange multipliers) between iterations. When the changes in the variables become small enough, it indicates that the algorithm has reached a stable solution.
>
> **Tolerance**: A tolerance value can be specified to determine the acceptable level of convergence. If the change in objectives or variables falls below this tolerance level, the algorithm can be considered converged.
>
> **Maximum Iterations**: In some cases, a maximum number of iterations is predefined. If the algorithm reaches this limit without meeting the convergence criteria, it stops regardless of the convergence status. This prevents the algorithm from running indefinitely.

All of these make sense, which I guess is the reason why it’s used by financial algorithms.

Next question: “From an AI perspective, what is the best convergence criteria for the NASDAQ”?

> From an AI perspective, determining the best convergence criteria for training an AI model, such as an SVM, for the NASDAQ market requires careful experimentation and analysis. The choice of convergence criteria depends on several factors, including the characteristics of the dataset, the complexity of the problem, and the **desired trade-off between accuracy and computational efficiency**.

We’ve come full circle. When I read that last line it felt like a confirmation that we’re on the right path—at least from the mind of one AI. Is there convergence criteria that could help AI to help us with this problem? If there is, we’re going to find it.

### Next Steps

The first step is to create the SVM indicator. I don’t believe we’ll be able to backtest the indicator, or use it within a strategy to run on a forward basis, but at the very least we’ll be able to compare it visually. There’s a thread on the NT8 forum from folks trying to do the same thing. NT8’s Jim provided some good feedback. You can view that thread [here.](https://forum.ninjatrader.com/forum/ninjatrader-8/strategy-development/1093691-svm-possible-in-nt8)

I’ll also be looking at the [AI Generate optimizer](https://ninjatrader.com/support/helpGuides/nt8/NT%20HelpGuide%20English.html?ai-generate.htm). This is NT8’s attempt at the use of AI and I know they are looking for feedback—let’s give it to them.

For example, apparently NT8 uses Monte Carlo Simulation as a convergence indicator for over-fitting — does this make sense?

According to ChatGPT:

> The choice between Monte Carlo methods and SVMs depends on the nature of the problem you are trying to solve. If your problem involves uncertainty, probabilistic modeling, or simulation, Monte Carlo methods may be more appropriate. On the other hand, if your problem is focused on classification or regression, and you have labeled or numerical data, SVMs could be a suitable choice.

Ultimately, Monte Carlo methods are said to be good for modeling uncertainty and randomness in financial markets, but I would say that the market **is not** random and that using a model for its ability to work with uncertainty is not the best use of AI’s ability for the purpose of forecasting the Market.

I know NT8 offers a simulated data feed, but they’re wrong for that. Every market is made up of price patterns that have been studied for thousands of years — you can read more about that [here](../2021-08-25-what-can-auction-mechanics-and-market/index.md). By contrast, SVM’s are machine learning tools made specifically for learning algorithms. What’s more, according to ChatGPT, it’s what AI wants. Their specialty is **classification and regression tasks**, which is why they’ve had such successful applications in stock price prediction, trend analysis, and market sentiment analysis. Then again, I’m just a trader; I really don’t know much about these things.

Up next… the “Random Forests” algorithm (late June) and Strategy 67 (June 1).
