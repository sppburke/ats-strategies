---
title: 'If NinjaTrader Has Ever Eaten Your Strategies After a Crash, This Is for You [RESEND] '
subtitle: I built a tool that automatically backs up your NinjaTrader strategies so you never have to rebuild them after a crash
date: '2026-02-18'
updated: '2026-02-18'
url: https://automatedtradingstrategies.substack.com/p/if-ninjatrader-has-ever-eaten-your-ab3
slug: if-ninjatrader-has-ever-eaten-your-ab3
post_id: 188390672
type: newsletter
section: Newsletter
audience: only_paid
entitlement: full
authors:
- Celan Bryant (CB)
wordcount: 861
comments: 0
reactions: 0
description: I built a tool that automatically backs up your NinjaTrader strategies so you never have to rebuild them after a crash
cover_image: images/b8727aa8-3f06-40f0-a525-bc759cec0b64_3750x1990.png
downloads:
- file: downloads/gdrive/nt8backuptool__1aFnuekPUljthHXkEqtKyv3svKmKkkeiS/NT8BackupTool.zip
  source: https://drive.google.com/file/d/1aFnuekPUljthHXkEqtKyv3svKmKkkeiS/view?usp=sharing
---

# If NinjaTrader Has Ever Eaten Your Strategies After a Crash, This Is for You [RESEND] 

*I built a tool that automatically backs up your NinjaTrader strategies so you never have to rebuild them after a crash*

> [Original post](https://automatedtradingstrategies.substack.com/p/if-ninjatrader-has-ever-eaten-your-ab3) · 2026-02-18 · Newsletter · paid subscribers

***Important:** There is no guarantee that ATS strategies will have the same performance in the future. I use backtests and forward tests to compare historical strategy performance. [Backtests](https://www.investopedia.com/terms/b/backtesting.asp) are based on historical data, **not real-time data** so the results shared are hypothetical, not real. Forward tests are based on live data, however, they use a simulated account. Any success I have with live trading is untypical. Trading futures is **extremely** risky. You should only use [risk capital](https://www.investopedia.com/terms/r/riskcapital.asp) to fund live futures accounts and if you do trade live, **be prepared to lose your entire account.** There are no guarantees that any performance you see here will continue in the future. I recommend using ATS strategies in **simulated trading** until you/we find the holy grail of trade strategy. This is strictly for learning purposes.*

---

**[For links to all strategies click here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

As a quick reminder, we’re on **the hunt for the holy grail of automated trading strategy**. If you have any questions, start with the [FAQs](../2022-05-26-frequently-asked-questions/index.md) and if you still have questions, feel free to reach out to me (Celan) directly at [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com).

**Technical Update:** It looks like my last post was caught in the middle of system outage, and many of you mentioned it never hit your inbox.

I’m re-sending the full piece today to ensure everyone has it. Apologies for the double-inbox if you were one of the lucky few who got it the first time!

---

I built a tool that automatically backs up your NinjaTrader strategies so you never have to rebuild them after a crash. It runs silently in the background, and if disaster strikes, you can restore everything in about 60 seconds. If you plan on using APMs or participating in the [Automated Portfolio Manager (APM) Experiment](../../strategy-descriptions/2026-02-15-the-apm-race-46-automated-portfolio/index.md), you’re going to want this.

## The Scenario

NinjaTrader shuts down unexpectedly on me. No warning, no graceful exit; it’s just gone. When I reopen, my Strategies tab is empty. Every single strategy; instruments, data series, parameters, accounts, all of it, wiped clean.

If you’ve been trading with NT8 for any length of time, you know this feeling. That moment where you stare at an empty Strategies tab and your stomach drops because you know exactly how long it took to set all of that up.

This used to happen to me with such regularity that it became expected. It’s one reason I started renting multiple servers to run strategies on. My only lifeline was a screenshot I’d take of my Strategies tab at the end of the day. Then, with the help of Claude, I created a program to automate the screenshot process. This helped a great deal, but it still left me zooming into a screenshot, squinting at parameter values, and manually re-adding each strategy one by one.

You know the drill: Click “New Strategy.” Select the instrument. Set the data series. Type in the parameters. Repeat. For e-v-e-r-y s-i-n-g-l-e strategy. I’ve had nightmares that felt better.

So I built a backup system.

<!-- paywall-break: everything below was behind the subscriber paywall -->

The core idea is simple: while NinjaTrader is running, a small script quietly copies your database file every 15 minutes. Not by brute-force copying it (that actually causes problems). I learned that the hard way too, when my first version locked the database and NinjaTrader started throwing “read-only database” errors every 10 seconds. Instead, it uses SQLite’s native backup command, which creates a clean copy without interfering with NinjaTrader at all.

It only creates a backup when something has actually changed, so it’s not wasting disk space. It keeps up to 50 backups and automatically deletes the oldest ones. And it runs completely hidden. There are no windows, no pop-ups, nothing. You won’t know it’s there until you need it.

## What Happens When You Need It

NinjaTrader crashes. Your strategies vanish. Instead of panicking, you:

1. Close NinjaTrader
2. Double-click RestoreBackup.bat
3. Pick a backup from the list (most recent is at the top)
4. Type YES
5. Open NinjaTrader

Your strategies are back. The whole process takes about a minute.

## How To Set It Up

The setup is a one-time thing that takes about 5 minutes:

1. Download the files (link below) and put them in a folder on your computer
2. Right-click **InstallAutoStart.bat** → **Run as administrator**
3. You should see a green “SUCCESS” message
4. That’s it — the backup now runs automatically every time you open NinjaTrader

I’ve included a detailed setup guide (Word doc) with the download that walks through everything step by step, including troubleshooting. It’s written assuming you’ve never touched a PowerShell script in your life, because honestly, I hadn’t either before all of this.

## The Download

**[Download Backup Files](../../../downloads/gdrive/nt8backuptool__1aFnuekPUljthHXkEqtKyv3svKmKkkeiS/NT8BackupTool.zip "source: https://drive.google.com/file/d/1aFnuekPUljthHXkEqtKyv3svKmKkkeiS/view?usp=sharing")**

The package includes 7 script files and a setup guide:

- **NT8StrategyBackup.ps1** — the backup engine
- **InstallAutoStart.bat** — one-time setup (run as administrator)
- **RestoreBackup.bat** — your emergency restore button
- **StartBackup.bat / StopBackup.bat** — manual start/stop if needed
- **NT8_Backup_Setup_Guide.docx** — full instructions with troubleshooting

No private data, no telemetry, no internet connection required after the first run (it downloads a small SQLite tool once). Just local backups of your local files.

Good luck, and if you have any issues or questions please reach out via chat or email. I accept direct messages from all subscribers.
