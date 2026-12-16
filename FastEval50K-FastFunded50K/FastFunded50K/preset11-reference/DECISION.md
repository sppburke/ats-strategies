# Funded account: which strategies (night of 14-15 Dec 2026)

Owner, 14 Dec ~21:40 CT: "if you think that the funded bot should be a different combination of strategies that are not in
the fast pass bot that you just built, you can switch them up. i want to maximize the risk adjusted return as we've done so far."

**Decision: keep VORB + VBreak2 (published settings), with the bot's slot windows.** Nothing tested beats it once the
settings are judged on years they were not chosen on. One account-level option is worth the owner's choice (two risk levels,
below). All figures are back-tests of payouts kept per account-year (90% of the payout), LucidPro $50K funded rules, $2 per
micro round trip; "dead" = the floor reached or the account stuck. Halves: A = account years starting 2019-11-25 to 2022-11,
B = starting 2023-01 to 2025-12.

## 1. Combinations (screen engine: each version's NinjaTrader trades, one position at a time)

`bot/funded_cv.py`: 2,592 account settings per combination (stop share, target, size, day cap, stop after a loss, payout
reserve, trades a day per member). Three readings: the best setting with dead within 10% in both halves (in-sample), the median
of its 20 best (plateau: one lucky corner does not carry it), and held-out (settings chosen on half A alone and scored on B, and
the other way round; the mean of the two).

| Combination | In-sample best | Plateau | Held-out | Worst held-out dead |
|---|---:|---:|---:|---:|
| VORB + VBreak2 (now) | $5,740 | $5,110 | **$5,555** | 29% |
| VORB alone | $4,519 | $4,519 | $4,646 | 16% |
| VBreak2 alone | $2,565 | $2,135 | $3,957 | 38% |
| VBreak2Opt alone | $5,215 | $4,527 | $2,220 | 0% |
| VORB + VBreak2Opt | $6,110 | $5,510 | $3,132 | 10% |
| VORB + VBreak2Opt + PressureFlowOpt | $6,714 | $6,278 | $3,839 | 45% |
| VORB + VBreak2 + PressureFlowOpt | $6,367 | $5,717 | $3,455 | 15% |
| VORB + PressureFlowOpt | $5,542 | $5,330 | $4,618 | 39% |
| VORB + VBreak2 + PressureFlow | $5,466 | $3,265 | $5,610 | 57% |
| VORB + VBreak2 + AutoStrategy101Opt | $1,974 | $734 | $2,659 | 53% |
| VORB + VBreak2 + Strategy60Opt | $4,752 | $1,718 | $4,288 | 13% |
| VORB + VBreak2 + Strategy56Opt MES | $4,624 | $3,869 | $4,365 | 30% |
| VORB + VBreak2 + RangeOpt | $7,491 | $2,970 | $7,074 | 12% |
| VORB + VBreak2Opt + Strategy9EnhOpt | $3,648 | $2,466 | $3,437 | 47% |

Why the higher in-sample rows do not win:
- **Optimized versions are tuned on these same years.** OrderFlox Optimized README: "The settings were chosen on the same
  2020-2026 history the tables show"; its walk-forward (settings chosen each year from earlier years) was below the vendor's
  values on NQ for all six strategies (VBreak2 grid 1: 1.26 against 1.79; PressureFlow: 1.32 against 2.14). NinjaBot Optimized
  README: "The settings were chosen on the same 2019-2026 history the tables show"; Range (optimized) has a one-contract Sharpe
  of 0.42 on MNQ over the whole history (1.22 since 2024) and is negative on ES and MES.
- PressureFlow helps only in its tuned form: the published version makes the pair worse (plateau $3,265).
- VORB + VBreak2 + RangeOpt: its best setting sits in a narrow corner (plateau $2,970 against $5,110 for the pair).
- `bot/funded_combo.py` (same engine, 864 settings) and `bot/funded_screen2.py` (the 50 strongest single versions) agree:
  Impulse, PressureFlow (published), MES versions, overnight ATS classes all lower the payouts.
- Paired check across all 2,592 settings (`bot/funded_pair.py`, same setting with and without the third member):
  + RangeOpt keeps both within 10% dead in only 11 settings; over the grid it lowers the mean payout ($2,785-3,113 to
  $1,347-2,193) and raises the mean worst-half dead rate (42-49% to 58-74%). Rejected.
  + PressureFlowOpt is better in 90% of the 215 settings that keep both within 10% dead, median +$195 a year (about 4%), dead
  rates about equal. A small, consistent gain, but only in the version tuned on these years (the published one lowers the
  payouts), so it is no evidence for the future; not worth porting and verifying a fourth strategy into the bot for it.
- Pre-open Impulse as the agents proposed it (entries before 08:30, forced out at 08:45; `bot/funded_cut.py`, same grid):

  | Combination | In-sample | Plateau | Held-out (dead) | Paired vs the pair (dead <=10%) | Grid mean worst dead |
  |---|---:|---:|---:|---|---:|
  | VORB + VBreak2 (now) | $5,740 | $5,110 | $5,555 (29%) | - | 44% |
  | Impulse published, pre-open + pair | $4,126 | $3,481 | $4,794 (13%) | better in 20%, median -$173 | 46% |
  | ImpulseOpt MNQ pre-open + pair | $5,511 | $4,615 | $4,399 (50%) | better in 78% of 97, median +$179 | 56% |
  | ImpulseOpt MES (edge) pre-open + pair | $4,782 | $4,219 | $4,398 (22%) | better in 9%, median -$78 | 56% |
  | ImpulseOpt MNQ pre-open + VORB + VBreak2Opt | $6,278 | $5,395 | $4,984 (31%) | better in 47%, median -$30 | 52% |

  The published Impulse lowers every reading; the tuned one adds blow-up risk across the grid and wins in-sample only together
  with VBreak2Opt, which does not survive the held-out reading.

## 2. Slot windows (bot-replica engine: the twin's signals and NinjaTrader-verified fills)

`bot/funded_win.py`, same reading (in-sample / plateau / held-out at dead within 10%):

| Windows | In-sample | Plateau | Held-out (dead) |
|---|---:|---:|---:|
| Now: VORB out at 11:15, VBreak2 from 11:30 | $5,596 | $4,242 | **$5,948** (13%) |
| VORB held to 14:30, VBreak2 from 11:30 | $4,248 | $2,036 | $4,974 (25%) |
| VORB out at 11:15, VBreak2 from 10:00 | $5,346 | $4,762 | $5,745 (32%) |
| VORB to 14:30, VBreak2 from 10:00 | $5,322 | $3,737 | $5,735 (30%) |
| VORB to 12:30, VBreak2 from 10:00 | $4,786 | $2,249 | $4,746 (34%) |

Two agents said the 11:15 exit "amputates" VORB; in the bot's own engine it does the opposite.

## 3. One account-level option for the owner (not changed yet)

`bot/funded_phase.py`: risk a smaller share of the room until the floor locks (a close above $52,100), the usual share after.
Best within 10% dead in both halves: 7.5% of the room before the lock, 10% after, day cap $300, no stop after a loss, payouts
only above $54,100 = the chosen 10% version except the first 7.5%. Back-test: A $7,525 (dead 0%), B $5,718 (dead 7%), against
the chosen 10% version's A $7,731 (dead 10.8%), B $6,339 (dead 5.3%). Plateau $5,754 against $4,756 for one level; held-out
$5,590 (dead 27%) against $5,948 (dead 13%). Less blow-up risk in the early weeks for about 6% less payout; the held-out reading
does not confirm it, so it stays a choice, not a change.

## 3b. Where the chosen "10% version" comes from (flagged by review R86)

`bot/funded_select.py` keeps, for each limit, the setting with the most payouts kept whose dead rate is within the limit in
BOTH halves. For 10% that winner is the same setting as the 5% version (A $8,119 dead 0%, B $3,073 dead 3.3%). The version
presented on 14 Dec and chosen by the owner as "10% version" is a different setting: the best kept per year among those near
10% (A $7,731 dead 10.76%, B $6,339 dead 5.35%, average 8%), i.e. it exceeds 10% in half A. The bot implements that one, and
the Analyzer references (`install_1214/funded_chain_v10.csv`) follow it. Choices for the owner: keep it as is, or the two-level
variant of section 3 (within 10% in both halves: A 0%, B 7%; A $7,525, B $5,718).

## 4. Honest risk note on the chosen version

Settings chosen on one half reach 13% dead on the other half (bot engine), and the screen engine shows up to 29%. The "10%"
in "10% version" is an in-sample figure; out of sample it is more like 10-15%, and more in a bad year.

## 5. The agents (6 Neon xhigh + 6 Astra ultra; read-only, pack in `pack/`)

All six Neon answers (F1-F6) and the first two Astra answers (A1, A2) keep VORB + VBreak2 as the core; none proposes replacing
it. Their additions, each proposed by several of them: VBreak2Optimized, PressureFlow (published or optimized), Impulse before
the open, MORB overnight (Neon); overnight AutoStrategy101 / Strategy60 (Astra). Each was run above; none survives the held-out
reading.
Astra A3-A6 were paused after A2 (22:04) to give the one agent slot to the bot's safety reviews (R84/R85 and the v8/v9 fixes):
with every answer so far agreeing on the core and every proposal tested, more opinions would not change the decision.
Answers: `answers/F*.md`, `../../2026-12-08-per-future/reports/FM_A*.md`.
