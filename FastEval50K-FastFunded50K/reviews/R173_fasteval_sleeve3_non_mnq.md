# Third sleeve and non-MNQ strategies for the prop accounts

22 December 2026. Read-only study; no project file was changed.
IS is 2019–2023. OOS is 1 January 2024 to 13 November 2026. All money is per **one micro contract** after fees and slippage, unless stated.

## 1. Verdict

| Question | Verdict | Why |
|---|---|---|
| (a) Add a third sleeve to `FastEval50K` / `FastFunded50K` | **NO-GO. Keep both pure MNQ VORB + VBreak2.** | No sleeve raises funded payouts by more than its sampling error in either period. At half of the back-tested edge the gains shrink to a few hundred dollars or turn negative, and more accounts die. In the evaluation, no sleeve helps in both periods. |
| (b) Build a non-MNQ strategy for Tradeify $150K / $300K | **NO-GO. Nothing on disk merits a NinjaTrader build. Keep spending $0.** | No candidate passes the six gates. The good ones are also published strategies, which Tradeify §6.6 excludes. The gold results come from the 2024–2026 gold market, not from a rule. |

Three findings drive this:

1. **Gold's profit is the period, not the strategy.** Of 39 generic trend rules on gold, 3% made money in 2018–2023 and 90% in 2024–2026.
2. **The only sleeves with a real record in both periods trade the S&P (MES).** They are mostly the same bet as MNQ: 70–79% of their trades overlap an MNQ position in the same direction. Tradeify and Lucid both ban holding them against MNQ.
3. **One strategy cannot do both jobs.** Tradeify requires a bot that runs at no other firm, so a sleeve used at Lucid is lost for Tradeify.

## 2. How it was tested

- **Logs.** 1,516 NinjaTrader trade logs from three studies on disk were re-scored with one cost model. 1,327 of them are not NQ/MNQ. The per-future study has no GC, RTY, YM, 6E or SI; those come from the November 17-market study.
- **Costs.** Tradeify's published fee plus one tick per side: MGC and MCL $4.12 a round trip, MES $4.32, MYM and M2K $2.82. "Stress" adds two more ticks. Inside the Lucid account, MNQ costs $2.00 and each sleeve $0.80 less than these figures.
- **Prop-legal replay.** The leading sleeves were replayed on one-minute bars with a protective stop of one 20-day median session range and a forced exit at 15:45 CT (15:05 CT inside the day bot).
- **Account simulator.** It reproduces the bot's reference exactly: $7,525 a year with 0% dead and $5,718 with 6.5% dead (`funded_mix/DECISION.md` §3). A control sleeve earning a sure $13 a day raised payouts, as it should.
- **"Dead"** means the floor was hit, or one micro no longer fits the remaining room.
- **"Half edge"** removes half of the average profit per trade. It is the project's own planning standard.
- **OOS is not always clean.** Classes named "Optimized" were tuned on data that includes 2024–2026. The code of ATS strategies 1, 32, 45 and 57 was published before 2024, but the market was picked afterwards. Strategy 3's 88-minute bars were only published in July 2026.

How much tuning flatters: MES PressureFlow Optimized has a 2025–2026 Sharpe of **1.68** with today's settings. With settings chosen on data up to 2024 it has **0.69** (`finals.json`, `holdout_2025_2026`). Crude and natural gas picks chosen the same way lost money (−1.71 and −0.33).

## 3. Top five non-MNQ candidates

Rule: best OOS Sharpe per market, at least 100 OOS trades, and a worst drawdown per micro under Tradeify's $4,500 limit. One exception: crude Strategy 4455 scores higher (1.73) but has no stop of its own and earns about $5 a trade, so Impulse takes the crude slot.

| # | Sleeve | Rule family | Trades IS / OOS | OOS win rate | OOS profit factor | OOS Sharpe [90% range] | OOS Calmar | OOS max drawdown | IS Sharpe | Daily correlation with MNQ pair |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **MES** PressureFlow Optimized | Overnight bias + opening-range breakout | 370 / 239 | 51.5% | 1.74 | 1.74 [1.04, 2.19] | 4.12 | $458 | 0.14 | 0.28 |
| 2 | **MGC** ATS Strategy 57, 17 min | Gap-bar momentum, MACD exit | 138 / 105 | 56.2% | 2.38 | 1.45 [0.74, 2.12] | 3.24 | $767 | −1.18 | 0.09 |
| 3 | **MCL** NinjaBot Impulse Optimized | Impulse / EMA momentum | 374 / 213 | 48.4% | 1.57 | 1.20 [0.18, 1.91] | 1.31 | $957 | 0.14 | 0.06 |
| 4 | **M2K** ATS Strategy 45, 1 min | MACD pullback | 381 / 229 | 52.0% | 1.30 | 0.81 [−0.03, 1.63] | 0.66 | $1,112 | −0.13 | 0.01 |
| 5 | **MYM** ATS Strategy 32 (CT), 59 min | LinReg × VWMA cross | 58 / 218 | 46.8% | 1.29 | 0.78 [−0.15, 1.70] | 0.57 | $1,490 | 0.47 | 0.03 |

**Luck bar.** Among 200 books with no edge, the best would show a Sharpe of about 1.63 over this period. Only the first row is above it, narrowly.

### Prop-firm fit

| Sleeve | Liquidity (Nov 2026 daily volume) | Hours and news | Tradeify |
|---|---|---|---|
| MES PressureFlow | 1,685,557 | Day only (09:11–13:32 CT entries) | **Blocked**: published code; opposite to MNQ in 6% of trades |
| MGC Strategy 57 | 380,546; 127 contracts in a typical minute at 02:00–03:00 CT | Mostly overnight (17:18–05:42 CT) | **Blocked**: published code; no trade in 47% of weeks, but Tradeify wants one every week |
| MCL Impulse | 155,016 | Entries 07:27–09:16 CT, so it can hold through the Wednesday 09:30 CT oil report, a restricted release at MFFU | **Blocked**: published code; idle in 23% of weeks |
| M2K Strategy 45 | 110,188 | Mostly overnight and morning | **Blocked**: published code; opposite to MNQ in 37% of trades |
| MYM Strategy 32 | 186,482 | Night and early morning | **Blocked**: published code; opposite to MNQ in 32% of trades |

### The six promotion gates

| Gate | MES PressureFlow | MGC S57 | MCL Impulse | M2K S45 | MYM S32 |
|---|---|---|---|---|---|
| 1. Written hypothesis before the search | Fail | Fail | Fail | Fail | Fail |
| 2. Walk-forward and cost stress | Partial: walk-forward 1.13, but IS stress −0.15 | Fail | Fail: walk-forward −0.51 | Fail | Partial: no walk-forward |
| 3. Both periods positive at half edge | Fail: only $457 earned in all of IS | Fail | Fail: about $70 a year in IS | Fail | Not shown: IS is 58 trades, all 2023 |
| 4. 200 past trades and 30 forward | 609 / **0** | 243 / **0** | 587 / **0** | 610 / **0** | 276 / **0** |
| 5. Improves the joint account | Fail | Fail | Fail | Fail | Fail |
| 6. Review, canary, rollback | Not started | Not started | Not started | Not started | Not started |
| **Result** | **Fail** | **Fail** | **Fail** | **Fail** | **Fail** |

### Others checked

| Sleeve | IS Sharpe | OOS trades | OOS Sharpe | OOS max drawdown | Note |
|---|---:|---:|---:|---:|---|
| **MES VBreak1 Optimized** | **1.10** | 202 | 1.16 | $863 | Most even record in both periods; tuned |
| MES MORB V1 Overnight Optimized | 0.92 | 262 | 1.10 | $1,063 | Even; correlation 0.28 |
| MES VBreak2 Optimized | 0.74 | 431 | 1.44 | $1,384 | Even; 79% same side as MNQ |
| MGC Strategy 3, 88 min | −0.45 | 2,525 | 1.51 | $6,292 | One micro can break a $4,500 account |
| MGC Strategy 1, 60 min | −0.65 (2023 only) | 1,214 | 1.16 | $5,000 | See section 4 |
| MGC Strategy 45 | 0.08 | 230 | 0.99 | $1,723 | |
| MCL Strategy 4455 | −0.75 | 101 | 1.73 | $103 | No stop of its own; wins 98% of trades for about $5 each |
| MCL PressureFlow | 0.20 | 286 | 0.54 | $661 | Best crude walk-forward (1.01), but tiny profit |
| MHG (copper) Strategy 66a | 0.37 | 117 | 0.70 | $993 | No copper micro at Tradeify or Lucid |
| MYM AutoStrategy 93 | 0.73 | 27 | 0.89 | $492 | Too few trades |

**Markets with nothing:**
- **6E / M6E:** 0 of 22 logs made money OOS. A round trip costs 5–9% of the day's range, against 0.4–2.0% on MNQ.
- **ZN:** 1 of 78 made money, with a Sharpe of 0.01. Tradeify does not offer it.
- **NG:** 3% of 77 logs made money.
- **SI / SIL:** the best has a Sharpe of 0.72 with a $14,294 drawdown per micro. Tradeify does not offer SIL.

## 4. Why gold looks good, and why that is not enough

| Test | 2018–2023 | 2024–2026 |
|---|---:|---:|
| 39 generic trend rules on gold: share that made money | 3% | 90% |
| The same rules on crude, copper, euro, Dow, Russell | 0–3% | 0–13% |
| Strategy 1 rebuilt on older gold data, net per MGC | **−$9,032** | +$23,572 |
| London-open breakout (the 19 December lead), Sharpe | 0.13 | 1.08 |
| 240 variants of that breakout: share above zero | 16% | 67% |

- **It is not only cheaper costs.** Before any cost, Strategy 57 lost 4.1% of a day's range per trade in 2019–2023 and made 20.9% in 2025–2026. Strategy 1 went from −2.7% to +6.0%.
- **The Strategy 1 rebuild is close to the real one.** 83% of its entries match the NinjaTrader log by minute and side.
- **Published ideas did not help.** I tested 12 rules from the literature (time-series momentum, Asian and London drift, first-hour continuation, reopening gap) on six non-equity markets. Only 1 of 72 made money in 2018–2023, at a Sharpe of 0.17.
- **Earlier searches agree.** On 19–20 December, 86 gold rules and 165 rules on five markets were tried, and none passed.

## 5. Tradeify: rules and money

**What the agreement requires** (captured 30 November 2026):
- **Sole ownership:** "no one else has access to or is using it". Every strategy above is published to subscribers, so none qualifies.
- **Exclusive use:** the bot may not run at another prop firm.
- **No opposing positions in a product group, including accounts at other firms.** MES, MYM, M2K and MNQ are one group. That leaves metals, energy and currencies.
- **Not settled:** whether unattended NinjaScript is allowed, how the VPS login rule applies, and what the required live video of you enabling the code involves.

**Average result of one purchase, after the list fee ($369 / $525).** The risk per trade was picked with hindsight on 2024–2026, so these figures are generous.

| Strategy | Account | 2024–26, full edge | 2024–26, half edge | 2019–23 |
|---|---|---:|---:|---:|
| MGC Strategy 1 | $150K | +$1,912 | +$465 | −$369* |
| | $300K | +$6,169 | +$1,981 | −$525* |
| MGC Strategy 3 | $150K | +$2,037 | +$532 | −$351 |
| | $300K | +$7,022 | +$2,131 | −$487 |
| MGC Strategy 57 | $150K | +$1,186 | −$156 | −$369 |
| | $300K | +$2,886 | +$20 | −$522 |
| London-open breakout | $300K | +$97 | −$398 | −$406 |
| MCL Impulse | $300K | +$1,024 | −$219 | −$421 |

\* This log starts in May 2023; the rebuild in section 4 covers the earlier years.

So Tradeify on gold is a bet that the 2024–2026 gold market continues. If it does not, the whole fee is lost.

## 6. Third sleeve inside the MNQ account

Setup: LucidPro $50K funded, $2,000 end-of-day floor, 40% consistency, $300 day cap, preset 11. The pair alone, on resampled history, keeps **$6,285** a year in 2019–23 (7.4% dead) and **$6,079** in 2024–26 (25.7% dead).

Change in payouts kept per account-year, with 90% ranges. Index sleeves are blocked or closed when MNQ goes the other way. Sleeves were allowed to enter overnight, which the current bots do not do; limiting them to 07:00–15:00 CT did not change the verdict.

| Added sleeve | 2019–23, full edge | 2024–26, full edge | 2019–23, half edge | 2024–26, half edge | Change in dead at half edge |
|---|---:|---:|---:|---:|---:|
| MES VBreak1 Optimized | +$678 [−305, +1,759] | +$697 [−729, +2,298] | +$257 | −$22 | +4.5 / +7.5 pts |
| MES MORB V1 Overnight Opt. | +$873 [−839, +2,634] | +$1,181 [−416, +3,032] | +$283 | +$230 | +11.5 / +4.0 |
| MES VBreak2 Optimized | +$564 [−1,011, +2,010] | +$947 [−1,126, +2,864] | −$126 | −$11 | +16.6 / +11.6 |
| MES PressureFlow Optimized | +$17 [−1,081, +960] | +$760 [−397, +2,141] | −$64 | −$178 | +6.6 / +3.1 |
| MCL Impulse Optimized | +$392 [−899, +1,777] | +$899 [−1,040, +3,205] | +$288 | +$277 | +7.0 / +3.1 |
| MGC Strategy 57 | −$484 [−1,440, +264] | +$1,494 [−340, +4,071] | −$484 | +$462 | +4.9 / +3.9 |
| M2K Strategy 45 | −$94 [−1,248, +975] | +$992 [−267, +2,575] | −$182 | +$486 | +4.9 / +0.2 |
| MYM Strategy 32 | −$26 [−625, +474] | +$848 [−1,002, +2,942] | −$89 | +$461 | +2.4 / +2.9 |

**Every range includes zero.**

- **More MNQ risk does about the same job.** In 2024–26, raising the pair's own risk by 15% adds $562 with 2.3 points more dead. The best even-handed sleeve (MES VBreak1) adds $697 with 2.5 points.
- **Choosing settings on one period and scoring on the other:** 4 of 13 sleeves helped both ways, by $43 to $726 a year. One of the four made 27 OOS trades.
- **Across 368 configurations,** 18 (5%) raised payouts in every window without more dead accounts. All 18 are Dow (MYM) strategies: 15 are AutoStrategy 93, with its 27 OOS trades, and 3 are Strategy 28, which lost money in the 15:45 CT replay.

**Does a weaker sleeve dilute the $300 cap?** Yes, but modestly.
- Most sleeves push out up to 59 of the pair's roughly 440–500 entries a year. Strategy 1 on gold pushes out 115 in 2024–26.
- Separate caps for each sleeve gave no consistent improvement.
- The larger leak is the payout rules. In 2024–26, Strategy 1 on gold earned $11,572 a year in the account, and payouts rose only $1,424.

**Evaluation (`FastEval50K`).** Pass rate per account, 2019–23 / 2024–26:

| Setup | Pass rate |
|---|---:|
| **Pair alone** | **45.5% / 45.8%** |
| + MGC Strategy 57 | 44.8% / 44.8% |
| + MGC Strategy 1 | 44.1% / 42.0% |
| + MCL Impulse | 43.7% / 41.6% |
| + MES VBreak1 | 45.2% / 45.1% |
| + MES MORB V1 Overnight | 43.6% / 47.3% |

**Other ideas for a third slot, all rejected:**
- **Eleven other MNQ rules** (momentum, range, impulse, PressureFlow and others): all lowered payouts in 2019–23.
- **Afternoon:** none of those eleven logs has more than nine entries after 14:30. The last-half-hour rule lost 0.13 of its risk per trade on NQ and 0.04 on ES.
- **Mean reversion:** fading overnight sweeps made 0.05 of its risk per trade on NQ but lost in 2024–26. It lost 0.17 on ES. Gap fades lost on both.
- **MES in place of MNQ when the account is tight:** payouts fell by $981 to $3,517 a year.

## 7. Action plan

**Now**
1. Leave `FastEval50K v47` and `FastFunded50K v8` unchanged. No third sleeve.
2. Buy nothing at Tradeify. Build nothing for it.

**Days 1–30, at no cost**

3. Ask Tradeify in writing: does a privately written bot with no shared logic satisfy §6.6 while other bots of yours run elsewhere? Is unattended NinjaScript allowed? How does the VPS login rule apply?
4. Write a one-page gold hypothesis of your own. Freeze the rule, costs, stop and pass marks **before** any test.
5. Start two forward logs on the `a7-max` demo:
   - **MES VBreak1 Optimized**, the only sleeve worth watching for the MNQ account. It trades about 70 times a year, so 30 trades take about five months.
   - **MGC Strategy 1**, only to see whether the gold market persists. It trades about 420 times a year. It can never go to Tradeify, because the code is public.

**Days 31–60**

6. Test the frozen gold rule in Python on 2018–2026. It needs a profit in both periods at half edge and $6.12 a round trip, at least 200 trades, and a trade every week. If it fails, stop. No NinjaTrader replay before it passes.

**Days 61–90**

7. Review. The default stays NO-GO. It changes only if:
   - **Third sleeve:** at half edge, the low end of the 90% range is above zero in both periods, dead accounts rise by no more than 1 point, and 30 forward trades are done.
   - **Tradeify:** all six gates pass, and the written answers from step 3 are positive.

**A better use of the research time.** In 2024–26, about a quarter of the pair's resampled accounts end stuck: one MNQ at VORB's stop now risks about $225, against $97–168 in 2020–2023. None of the 20,000 hit the floor. Stuck accounts keep $266 a year; the others keep $8,094. I have not found the fix; swapping to MES made payouts worse.

## 8. What this study does not show

- No candidate has forward trades yet.
- Real slippage on MGC at night was not measured; one tick per side is an assumption.
- Rule texts date from 30 November 2026. Check them again before any purchase.
- Only LucidPro rules were simulated for the third sleeve. MFFU has no consistency rule, so the cap result does not carry over there.
- Silver and natural gas were scored from their logs only, not replayed on minute bars.

## 9. Sources

Paths are under `/mnt/data/ats-strategies-backtests/` unless they start with `/`.

| What | Where |
|---|---|
| Gates | `/home/<user>/.gemini/antigravity-cli/brain/2b1c061a-64d8-4b16-814f-244a1dcc6f24/final_12month_prop_framework.md`, section 6 |
| Pair decision and simulator reference | `2026-12-14-fast-pass/funded_mix/DECISION.md`; `2026-12-14-fast-pass/bot/funded_phase.py`, `twin.py` |
| Event and time-of-day rules | `2026-12-14-fast-pass/ideas.py` (re-run from a scratch copy) |
| Per-future finals and 2025–26 holdout | `2026-12-08-per-future/finals/finals.json`; `/mnt/data/ats-strategies/PER-FUTURE-ALL-RESULTS.csv` |
| Index of per-future logs | `2026-12-13-results/g3/run_final/qualified.json` |
| MES PressureFlow log | `2026-12-08-per-future/reports/stage3_runs/stage3_orderflox_OpenPressureFlowOptimized_MES_53dc965c5c/trades.csv` |
| MES VBreak1 log | `2026-12-13-results/g2/runs/all_stage3_orderflox_OpenVBreak1Optimized_MES_8de8d6cc94/trades.csv` |
| MCL Impulse log | `2026-12-08-per-future/reports/stage3_runs/stage3_ninjabot_OpenImpulseOptimized_CL_1a06f8cedd/trades.csv` |
| MGC S57, MGC S3, M2K S45 logs | `2026-11-17/runs/fit_Strategy57`, `fit_Strategy3`, `fit_Strategy45` → `by_instrument/` |
| MGC S1, MYM S32 logs | `2026-11-17/runs/oos_ap_ct_def_Strategy1_MGC60_8_r4`, `oos_ap_ct_def_Strategy32CT_YM59_53_r4` |
| November study | `2026-11-17/REPORT.md` section 4; `2026-11-17/REPRODUCTION.md` sections 7 and 9 |
| Minute bars | `2026-12-03-regime-research/data/bars2/`; `2026-12-08-per-future/data/bars/` |
| Volumes | `futures-liquidity-2026-11/` |
| Tradeify rules | `/mnt/data/prop-firm-plan-2026-12-02-evidence/firm-rules/tradeify-report.md` lines 61–64 and 182–250 |
| Lucid hedging and products | same folder, `lucid-report.md` lines 95 and 183 |
