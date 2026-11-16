---
title: 'Comments on: Automated Trading Strategy #0'
post: index.md
post_title: 'Automated Trading Strategy #0'
url: https://automatedtradingstrategies.substack.com/p/automated-trading-strategy-0/comments
slug: automated-trading-strategy-0
date: '2022-06-03'
section: Strategy Descriptions
kind: comments
strategies:
- '0'
comment_count: 2
---

# Comments — Automated Trading Strategy #0

**ianmackers** · 2024-05-18 · ♥ 1

To mitigate the resetting of the strategy each day, could you not reset the "Dailylimitreached" automatically?

// Reset the Dailylimitreachedvalue at the first tick of the first bar of each session.
protected override void OnBarUpdate()
{
	if (Bars.IsFirstBarOfSession && IsFirstTickOfBar)
	{
		Dailylimitreached= false;
	}
}

> **Celan Bryant (CB)** *(author)* · 2024-05-18
>
> Thanks, Ian!
