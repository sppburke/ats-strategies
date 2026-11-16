---
title: 'Comments on: Automated Trading Strategy #48 '
post: index.md
post_title: 'Automated Trading Strategy #48 '
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-48/comments
slug: automated-trading-strategy-48
date: '2022-05-15'
section: Strategy Descriptions
kind: comments
strategies:
- '48'
comment_count: 7
---

# Comments — Automated Trading Strategy #48 

**B/O Trading Blog** · 2022-05-18

Hi ATS team,
I have a question in regards to the Strategy 48 implementation in NT8.
I noticed that there are two SMA variables both set to a period of 90 and was wondering if that's a typo.
SMA1				= SMA(Close, 90);
SMA2				= SMA(Close, 90);

Thanks!

> **Celan Bryant (CB)** *(author)* · 2022-05-18
>
> Hi Chris,  I enjoy your work. Thanks for the question. Where are you seeing this?
>
> > **B/O Trading Blog** · 2022-05-18
> >
> > Hi Celan,
> > Thanks, and I'm fascinated by your hunt for the holy grail as well. :)
> > I'm looking at the Strategy48.cs, lines 72 and 73.

> **Celan Bryant (CB)** *(author)* · 2022-05-18
>
> Ah, we're traders, not coders. We use the strategy builder in NT8 to create the code. The code is then exported and made available here so I can't answer your question. Are you able to duplicate performance results?
>
> > **B/O Trading Blog** · 2022-05-18 · ♥ 1
> >
> > Thanks for the quick response. Ok, makes sense. I'm still working on the implementation. I'll let you know soon.

---

**B/O Trading Blog** · 2022-05-18

One more question, for clarification. Not trying to be nit-picky.
In the post, it states:
Enter Long when:
Close price is less than the entry price (“position.Averageprice” in NT8)
I assume that should be 'Exit Long', correct?

> **Celan Bryant (CB)** *(author)* · 2022-05-18
>
> You assume right. It should be corrected now. Thanks for the spot.
