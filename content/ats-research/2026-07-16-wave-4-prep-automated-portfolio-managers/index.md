---
title: 'Wave 4: Who Watches the Strategies? (Part 3)'
subtitle: Package Updates, and Your Pre-Seed Checklist
date: '2026-07-16'
updated: '2026-07-16'
url: https://automatedtradingstrategies.substack.com/p/wave-4-prep-automated-portfolio-managers
slug: wave-4-prep-automated-portfolio-managers
post_id: 207293152
type: newsletter
section: ATS Research
audience: only_paid
entitlement: full
tags:
- Auction Translator
- Auction mechanics
- Order Flow
wordcount: 1273
comments: 0
reactions: 6
description: Package Updates, and Your Pre-Seed Checklist
cover_image: images/d9d083d3-e51c-4a00-ac47-e345c578b398_1538x948.png
downloads:
- file: downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/W4_ForwardTest_Package_v4.zip
  source: https://drive.google.com/file/d/1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/view?usp=sharing
- file: downloads/gdrive/atsq3q4licstrategies__14GvyKG5NqDFnc0CLvD1ZHf9X2OlH3ulD/ATSQ3Q4LICStrategies.zip
  source: https://drive.google.com/file/d/14GvyKG5NqDFnc0CLvD1ZHf9X2OlH3ulD/view
- file: downloads/gdrive/wave4atsapms-final__1z1XGYeIfBYm_pxOS908DqVd6ZWA-LAf1/Wave4ATSAPMs_FINAL.zip
  source: https://drive.google.com/file/d/1z1XGYeIfBYm_pxOS908DqVd6ZWA-LAf1/view?usp=sharing
- file: downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.pdf
  source: https://drive.google.com/file/d/1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/view?usp=sharing
---

# Wave 4: Who Watches the Strategies? (Part 3)

*Package Updates, and Your Pre-Seed Checklist*

> [Original post](https://automatedtradingstrategies.substack.com/p/wave-4-prep-automated-portfolio-managers) · 2026-07-16 · ATS Research · paid subscribers

***Important:** ATS strategies, alerts, strategy licenses, research posts, backtests, forward tests, and downloadable materials are provided for educational, research, and simulated-trading purposes only. Nothing published by ATS is financial advice, investment advice, personalized trading advice, or a recommendation to buy or sell any futures contract live. Any ATS strategy license grants access to strategy research and educational materials for personal study, backtesting, and simulated trading. It does not authorize, instruct, or recommend live futures trading. Backtests are based on historical data and are hypothetical. Forward tests may use live market data, but they are run in simulated accounts unless explicitly stated otherwise. Simulated results do not involve real capital, real execution risk, real slippage, real commissions, emotional pressure, or the possibility of account liquidation. There is no guarantee that any ATS strategy will perform the same way in the future. Futures trading is extremely risky and can result in substantial losses. Anyone who chooses to trade futures live does so independently and should use only risk capital they can afford to lose.*

If you have any question, comments or concerns, please contact me here: [AutomatedTradingStrategies@protonmail.com](mailto:AutomatedTradingStrategies@protonmail.com)

**[For Links To All Strategies Click Here](../../strategy-descriptions/2021-08-06-strategy-descriptions/index.md)**

---

[Part 1](https://automatedtradingstrategies.substack.com/p/the-2026-q3q4-forward-test-the-tools "not in this archive: the post was deleted from the site (HTTP 404 on 2026-11-16)") laid out the whole Q3/Q4 Forward Test Portfolio, 46 ATS strategies, the windows they run in, and the machinery behind it. [Part 2](../../strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md) delivered the licensed eleven, 6 of them never published anywhere before, with the download window open until August 10. Today the automated portfolio managers (APMs) arrive and what a glorious day it is. This post is their introduction and your pre-Seed checklist. I’m doing this in parts because I know some of you are doing this for the first time.

Friday brings the last part, the Wave 4 Guide and the Wave 4 Seed installer, and Sunday evening the test goes live.

**REMINDER:** The 6 new strategies are available for download until **August 10**. One month. After that they come off the site.

#### Where This Fits

Wave 4 is the whole operation: the Q3/Q4 Forward Test Portfolio of 46 strategies, the portfolio managers that will run them, and the tools to run it all, released in parts and live July 19.

![](images/d9d083d3-e51c-4a00-ac47-e345c578b398_1538x948.png)

On Friday I’ll publish the final setup post, featuring something I’m genuinely excited about: **<mark>The Seed</mark>**, a one-double-click installer that sets up the entire Wave 4 book for you. All 46 strategies and all 9 portfolio managers land on their own sim accounts with the right instrument, data series, trading windows, and license, everything disabled until you choose to enable it. You extract a zip, double-click one file and type GO. No Python, no command line, nothing to install. A fresh machine goes from empty to fully set up in about 10 to 15 minutes, and most of that is the strategy compile.

I can’t tell you how painful this was to create, but it was worth it. You’ll see what I mean when you use it. It did, in less than a second, what would have taken me hours. Not to mention the fat-finger slips, which have actually occurred on live tests before.

For the Seed to work on Friday, your installation needs to be current. You need all 35 non-licensed strategies, all 11 licensed strategies, and all 9 APMs installed. I did it like this because you need to make sure everything compiles first.

#### The Portfolio Managers

**For anyone new here:** An Automated Portfolio Manager (APM) sits on its own sim account and watches the fills coming from the child strategies, the 46 you installed this week, and its whole job is deciding which of those signals to trust. One manager pauses a strategy when its losses start clustering. Another fades the panic and leans in. Another just enforces damage limits, no questions asked.

Part 1 described the institutional version of this: the desk head who allocates and benches without ever placing a trade. An APM is that desk head, written in code, awake for every session.

The APM add-on is available for download below. Nine portfolio managers, in two families:

![](images/31a76d4a-d122-47ad-98a7-dbd91070b725_1294x464.png)

I’ll also be sending out a wicked Dashboard with the final Wave 4 Guide that automatically tracks all nine APMs for you.

**Why these nine.** The research stable is bigger than this, and the full logic stays in the shop, but the selection principle is simple: every manager here survived the same gauntlet, head-to-head runs on identical signal streams, and each one made the cut by being a different theory of the same problem. Four generations of the Hadiya line earn their seats because each one answers a weakness the previous one exposed, and I want the succession tested in the open.

Cary is the statistician, Carl is the skeptic, Sentinel is the bouncer at the door.

The two exit managers are in the field because the research kept showing that entries are only half the trade; sometimes the whole difference between two managers is who got out better. Nine managers, nine theories, one signal stream. The forward test decides which theory holds.

<!-- paywall-break: everything below was behind the subscriber paywall -->

***Important: this is not the APM guide.** That’s coming with Friday’s post, along with the APM Dashboard, the settings that matter, and how to read their audit logs. Import them today so Friday’s Seed can find them.*

#### Package Updates: Check Your Version, Re-Download If Needed

The strategy packages have been through several fixes since the first release. Your downloaded zip’s filename tells you which version you have. Here’s the history and what it means for you:

![](images/84153f15-1d02-468c-8de0-d2770344b6a5_1304x614.png)

**The licensed add-on was also updated.** If you downloaded the licensed strategies **before the afternoon of July 13**, re-download and re-import it: it fixes Strategy 115’s daily caps and Strategy 3Enh’s stop/target settings. All three of the downloads have been updated and are available below.

**The simple path: re-download both, reinstall, recompile.** It takes ten minutes, guarantees you match the recorded configurations the published stats came from, and guarantees Friday’s Seed sets up exactly what was tested.

If you’d rather fix parameters by hand (or already have live instances you don’t want to reinstall under), here is the complete list of what changed. These are the correct values as they come in v4:

![](images/8c97bc34-c3ad-4fa5-b317-6e500b21ae26_1310x1562.png)

*(The licensed fixes, 115 and 3Enh, can't be edited by hand since that code comes compiled; those two require the re-downloaded add-on.)*

#### Your Checklist Before Friday

1. **[Strategy package](../../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/W4_ForwardTest_Package_v4.zip "source: https://drive.google.com/file/d/1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/view?usp=sharing") (unlicensed)**: filename older than v4? Re-download from the link, re-copy the source files, recompile. On v4 already? You’re current.
2. **[Licensed add-on](../../../downloads/gdrive/atsq3q4licstrategies__14GvyKG5NqDFnc0CLvD1ZHf9X2OlH3ulD/ATSQ3Q4LICStrategies.zip "source: https://drive.google.com/file/d/14GvyKG5NqDFnc0CLvD1ZHf9X2OlH3ulD/view")**: downloaded before July 13 afternoon? Re-download from the link and re-import via Tools → Import.
3. **[APM add-on](../../../downloads/gdrive/wave4atsapms-final__1z1XGYeIfBYm_pxOS908DqVd6ZWA-LAf1/Wave4ATSAPMs_FINAL.zip "source: https://drive.google.com/file/d/1z1XGYeIfBYm_pxOS908DqVd6ZWA-LAf1/view?usp=sharing")**: download it and import via Tools → Import. Then hands off until Friday.
4. **Compile check**: NinjaScript Editor → Compile → green. One broken file blocks every strategy on the platform, so this must be clean before the Seed.
5. **License key**: have it where you can find it. Friday’s Seed will offer to enter it everywhere for you.

For detailed instructions on the strategy package or the licensed add-on, consult [Part 1](https://automatedtradingstrategies.substack.com/p/the-2026-q3q4-forward-test-the-tools "not in this archive: the post was deleted from the site (HTTP 404 on 2026-11-16)") (Strategy Package) and [Part 2](../../strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md) (Licensed Add-on). Links in all posts have been updated.

Do those five and Friday is a simple download and double-click.

And here’s a look at the full [Q3/Q4 Forward Test, full table (PDF)](../../../downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.pdf "source: https://drive.google.com/file/d/1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/view?usp=sharing") for quick reference. **Trading windows are pre-set as defaults; do not change the Start/End Time parameters.** Quantity defaults to 1 contract; size to your own risk.

Questions, comments, concerns: send them in. **I’ll be going on vacation for most of August so now is the time! No question is a bad question.**

![](images/47f7dabd-3135-4060-9f0c-b0d09c95a2f2_1344x266.png)
