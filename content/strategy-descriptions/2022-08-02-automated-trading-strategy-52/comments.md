---
title: 'Comments on: Automated Trading Strategy #52'
post: index.md
post_title: 'Automated Trading Strategy #52'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-52/comments
slug: automated-trading-strategy-52
date: '2022-08-02'
section: Strategy Descriptions
kind: comments
strategies:
- '52'
comment_count: 8
---

# Comments — Automated Trading Strategy #52

**Jovana** · 2022-09-22

Hi, I have two question about the description of this strategy:

- In the command structure you have for the short exit and long exit "previous bar is greater than the Lower Bollinger Band". If I check the images I can see the condition are not set to compare the previous bar but the current bar. I have run the strategy on both, but the one with the current bar (like the settings in the image) match the results you have shown. I assume it is a typo in the text?

- What are the timeframes? Can I take the timeframes notes in the FAQ?

I'am have setup this strategy and will run this one  live on a paper trading account.

Happy Trading!

---

**Jovana** · 2022-09-23

Okay , sorry but one question more. For entry and exit are you waiting till the time is up and take the close price (trigger at once per bar close). Or do we open / exit direct when the condition has match. So in the last option the price could validate and you may at risk on "fake outs".

---

**Celan Bryant (CB)** *(author)* · 2022-09-23

Jovana, Great catch. This is more like a mistake than a typo. It also confirms that the screenshots are a good way to double check my work.

There are two bars that every command is essentially based on:
1) the bar that is currently forming or
2) the last fully formed bar.

The default is the last fully formed bar. So, unless you tell NT to 'Calculate.OnEachtick' or 'Calculate.OnPriceChange', it is going to use the last fully formed bar to use as a trigger for the command. For example, if you want to enter a long position as soon as the current bar breaks the high of the previous bar, you would set the price to Calculate.OnEachtick or Calculate.OnPriceChange.

I've made the following changes to the command structure and will look out for this in the future:

OLD: Closing price of the previous bar is greater than the Lower Bollinger Band (150 period, 3 standard deviations)

NEW: Closing price is greater than the Lower Bollinger Band (150 period, 3 standard deviations)

When you say time frames, do you mean the data series to use along with each instrument or the time period that the backtest was run in?

Thank you for these questions,
Celan

> **Jovana** · 2022-09-24 · ♥ 1
>
> Okay cool! Thanks for sorting this out! I'm in the process of learning and going trough all the information (it's a lot to catch up!). Yeah the timeframes are the 30 minutes, 60 minutes etc. So I have found this below the deep-sea photo in the article (not sure why I didn't notice it before).
>
> thx!!
>
> > **Celan Bryant (CB)** *(author)* · 2022-09-24 · ♥ 1
> >
> > You aren't crazy, I recently updated it because of your comment;)
> >
> > > **Jovana** · 2022-09-24
> > >
> > > Cool many thanks!!

---

**Celan Bryant (CB)** *(author)* · 2022-09-23

I'm a little confused by the question, but I think you're asking about the distinction between 1) the bar that is currently forming and 2) the last fully formed bar.

Unless specified, all of our calculations default to the last fully formed bar or 'per bar close' as you say. So, unless you tell NT to 'Calculate.OnEachtick' or 'Calculate.OnPriceChange' (which we don't), it is going to use the last fully formed bar to use as a trigger for the command.

And please, keep the questions coming. It makes us stronger.

> **Jovana** · 2022-09-24 · ♥ 1
>
> Yes this is exactly the answer on my question! It's very helpful and I understand better how to call this things! thanks a-lot!
>
> And I will keep posting the questions if I have them!  🙏
