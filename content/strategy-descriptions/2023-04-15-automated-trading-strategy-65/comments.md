---
title: 'Comments on: Automated Trading Strategy #65'
post: index.md
post_title: 'Automated Trading Strategy #65'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-65/comments
slug: automated-trading-strategy-65
date: '2023-04-15'
section: Strategy Descriptions
kind: comments
strategies:
- '65'
comment_count: 9
---

# Comments — Automated Trading Strategy #65

**SteveW** · 2023-04-23 · ♥ 1

Thanks Celan

So far 65 has been performing well in a simulated account.

I had some time over the weekend, so set up some backtests on 65 using a list of futures and time frames from 5-65 minutes.  When doing this, then looking at the half-hour of day entry chart, I think there are well-defined time periods when to use this strategy and other periods when it is better not to trade. I think this is consistent with what you released in 63: use backtests to potentially locate times/periods to trade.

So my thought is to add 2 fields to 65: simply “start time” & “end time” where the user can specify windows to trade.  I should be able to do this within the NT Strategy Builder (i.e. NT NinjaScript Editor will not be necessary.) The laborious part of this is to look at the half hour charts (the backtest can run while I am doing other things.)

What do you think of this idea?

> **Celan Bryant (CB)** *(author)* · 2023-04-24
>
> Hi Steve, Sounds like a good idea.  Looking up half hour charts is tedious, but if you're able to create setting options for start time and end time, at least you wouldn't have to change the strategy, just the settings--still saves a lot of time. In general, adding start and end time fields to any strategy would be helpful. Thanks for your help on this.

---

**Cesar Valdivieso** · 2023-05-24

Hello, I have set strategy #65 running, but I have some doubts that are bothering me. I will mention them below in order to find a solution:

The strategy is running on: (YM) / (65 minutes)

1) When I perform a backtest on strategy #65, it shows that the average number of daily trades is less than (1), meaning it would trade between 1 and 2 times a day. However, through my testing, I have observed that it trades much more than what the backtest indicates.

2) Due to the above, I don't have a clear idea of the number of trades it will make in a day, which holds me back from activating it completely.

3) The performance between last week and today (Tuesday, May 24th) has been average. It has experienced several losses, in fact, it has lost approximately 1K. Therefore, I would like to know if you can provide more details or suggest some configuration changes for the strategy in order to maximize its potential or properly adjust the asset and time frame.

I look forward to your comments.

> **Celan Bryant (CB)** *(author)* · 2023-05-24
>
> 1) When you say "activate it completely", do you mean go live? If so, I would monitor trades for at least 3 months to get a better understanding for how it works. You can also measure how much you trust the backtest by comparing against your weekly forward test. 2) Why are you running this on a 65 minute chart?
>
> > **Cesar Valdivieso** · 2023-05-24
> >
> > Thank you for your prompt response.
> >
> > Regarding implementing the strategy in a simulated account, I believe it would be the same as using a funded account (of course, considering the risks involved). Now, regarding the configuration, that's what I understood from the strategy post.
> >
> > https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-65
> >
> > I would sincerely appreciate it if you could tell me how I should configure it (instrument/time frame) if I am making any mistakes.
> >
> > I would also appreciate it if you could share your email address so that I can send you any necessary images to assist in configuring everything correctly.
>
> > **Cesar Valdivieso** · 2023-05-24
> >
> > sorry, it's not 65 it's 56, I have the strategy configured like this:
> >
> > Instrument: YM
> > Time Frame: 56 Minutes
> >
> > sorry for the confusion, what happens is that I have dyslexia.
> >
> > > **Celan Bryant (CB)** *(author)* · 2023-05-24
> > >
> > > What email address are you using for membership to the ATS Newsletter?

---

**Farmer** · 2023-05-29

Hola Celan, como estas. me gustaría compartir algunos comentarios contigo y la comunidad, al ser mi primera vez, me gustaría saber como hacerlo, teniendo en cuenta que la idea es compartir algunas imagenes para entender mejor. gracias.

---

**Celan Bryant (CB)** *(author)* · 2023-05-29 · ♥ 1

Hola Farmer, gracias, lo estoy haciendo bien. A partir de ahora, la mejor manera de compartir contenido con imágenes es a través de correo electrónico (AutomatedTradingStrategies-protonmail.com) y / o Substack Chat. Nota: No hablo español por lo que mi capacidad para comunicarse en spansih será limitada.
