# MGC intraday overextension reversion on LucidPro $50K

**Status:** designed and checked on synthetic bars only. No real bar has been read and no trial is registered.

**Expected verdict: `KEEP`** (don't trade it). At the reversion strength published for futures, trades gross 1 to 2 ticks against a $2.58 fee, and the design passed 0 of 24 synthetic histories. The one synthetic history that passed needed 18 to 21 ticks per trade. MGC also has a single feed (`PROVISIONAL_SINGLE_FEED`), so even a statistical `CHANGE` could not be acted on.

## Mechanism

**Who pays:** traders who need immediacy push gold away from its session average, for example around the London benchmarks (15:00 and 16:00 London, usually 09:00 and 10:00 CT) or after the COMEX open. Dealers absorb the flow and want compensation for the inventory. When the flow ends, part of the move comes back.

**Why they keep paying:** hedging and benchmark orders are scheduled and care about completion, not about a few ticks.

**The trade:** sell a push above session VWAP, or buy one below it, once the push stalls. Leave at a fixed multiple of the stop, at VWAP, or on the clock.

## Rules

| Item | Value | Why |
|---|---|---|
| Decisions | 5-minute closes, 07:45 to 11:55 CT | Inside the mandated 07:45 to 13:30 window, with an hour left to hold |
| Stretch | Distance from session VWAP at least `stretch_min` × the 20-session mean 07:45 to 13:30 range | **Parameter 1** |
| Stall | 60-minute extreme is 5 to 30 minutes old, the last 5-minute range is no larger than the 30-minute average, and the last 5 minutes closed back toward VWAP | Unexpected volatility goes with continuation (Bianco and Renò) |
| Stop | Mean of the last six 5-minute ranges, held to 14 to 37 ticks. Skipped above 74 | 37, not 38: `floor(150 / 38)` is 3 micros, below the mandated 4 |
| Target | `target_r` × stop, never beyond VWAP, at least 1.5 stops of room | **Parameter 2** |
| Exit | First of 10:00, 11:00, 12:00 or 12:55 CT that is at least 60 minutes away | The simulator aborts on a missing exit bar, so every slot is in `required_minutes`. 12:55 is before a 13:00 FOMC statement |
| Limits | 30 minutes between signals, 3 a day, no early-close sessions | |

Everything is a whole-tick difference from the session's first open, so shifting a back-adjusted feed changes no decision.

**Grid:** `stretch_min` 0.20, 0.30 × `target_r` 2, 3. Four arms.

- **Higher `stretch_min`:** fewer trades, more gross ticks per trade.
- **Higher `target_r`:** fewer targets hit, longer holds, more gross ticks per trade.

## Evidence

| Source (local library) | What it says | Direction |
|---|---|---|
| Safari and Schmidhuber 2025, pp. 13-21 | 16 futures including gold, 2010-2023. Moves over about 30 minutes or less revert (b = -0.912%, t = -13.6). Moves over an hour or more tend to continue unless they are strong. "Difficult to profitably exploit" after costs | Mixed |
| Krohn, Mueller and Whelan 2024, pp. 2-8 | Dollar moves reverse at the FX fixes, by about 2 bps on average and more after large imbalances. Returns net of costs are "significantly negative" for a trader without dealer access | Mixed |
| Evans 2017, pp. 3-5 | Moves before and after the 4 pm London fix are negatively correlated | For |
| Nagel 2011, pp. 1-4; Dai et al. 2023, pp. 1-3 | Reversal returns pay liquidity providers and grow with volatility (equities) | For |
| Bianco and Renò 2006, pp. 1-3 | Predictable volatility goes with reversal, unexpected volatility with continuation (S&P futures) | For the stall filter |
| Hauptfleisch, Putniņš and Lucey 2015, pp. 1-4 | COMEX futures lead gold price discovery on average, so some pushes are information | Against |
| Osler 2002, pp. 1-4 | Clustered stop orders extend currency moves | Against |
| Kaminski and Lo 2014, pp. 10-11 | For a mean-reverting strategy a stop "hurts expected returns to a first-order approximation" | Against tight stops |

Bhatti 2026 describes a similar VWAP fade, but states that it reports no empirical results. It is not evidence of an edge.

## Contract scaling and costs

The mandate expects tight stops to help by allowing more micros. On the harness's own LucidPro simulator the reverse holds inside the band.

| Stop | Micros on a fresh account ($150 risk) | Fee as a share of the stop | Fee plus 2-tick slippage, losing trade |
|---:|---:|---:|---:|
| 14 ticks | 10 | 18% | 47% |
| 25 ticks | 6 | 10% | 26% |
| 37 ticks | 4 | 7% | 18% |
| 38 ticks | 3 | 7% | 17% |

With the same injected drift, two trades a day and a 3-stop target, a 20-tick stop earned $2,892 a year (four seeds), against $6,826 at 28 ticks and $6,766 at 37, which are level within sampling error. With 4-tick slippage only the 37-tick stop was above zero, at $74.

In the second era gold is volatile enough that the cap binds on most trades (mean stop 36 of 37 ticks), so the stop is barely volatility-scaled there.

## Synthetic power at s = 1, B = 2000

Bars are a random walk plus transient pressure with a 30-minute half-life. A pressure share of 0.12 reproduces the published reversion slope. Volatility levels are round numbers from general knowledge, not measured on the staged feed. Cash is after-tax and bank-settled for five slots, averaged over histories, for the best arm on base cash in each era.

| Setting | Histories | Gross ticks per trade, 2023-24 / 2025-26 | Micros | Base cash a year | With 2-tick slippage | Passed |
|---|---:|---:|---:|---:|---:|---:|
| No reversion | 10 | 0.5 / -0.1 | 5.4 / 4.1 | -$1,104 / -$1,112 | -$1,166 / -$1,150 | 0 |
| **Published strength** | **24** | **1.3 / 1.1** | **5.1 / 4.1** | **-$1,054 / -$1,059** | **-$1,153 / -$1,146** | **0** |
| 3 times the pressure share | 10 | 6.0 / 2.6 | 4.5 / 4.0 | -$95 / -$1,057 | -$914 / -$1,136 | 0 |
| 7 times the pressure share | 10 | 11.1 / 8.2 | 4.2 / 4.0 | $2,036 / -$1,145 | -$243 / -$1,168 | 0 |

- **Zero passes in 24** puts the 95% upper bound on power at 12%. In 93% to 96% of simulated years, depending on the arm and era, no payout arrives.
- **The pipeline can pass.** With volatility held at 2024 levels and an injected drift of 1 tick a minute, arm `s20_r3` returned `CHANGE` at 20.7 and 17.9 gross ticks per trade, earning $9,760 and $8,487. That is one history, so it is a control and not a power estimate.
- **The hardest gates** are `half_edge` and 4-tick slippage (`track2_2x`).
- **The cap is not the only problem.** Raising it to 150 ticks at published strength (8 histories, earlier 0.30/0.45 grid) still lost $952 to $1,008 a year in the second era, at about 1.8 micros.
- **Screening:** an arm was dropped on a B = 250 pass only when a mandatory stress lost money by more than four standard errors. Anything left went to the full B = 2000 judge.

Full results are in `reports/synthetic_power.json`. `power_analysis.py` reproduces them.

## Stakes

| | |
|---|---|
| Wrapper and baseline | LucidPro $50K, five slots, $156.10 fee, against `no_trade` |
| `delta_min` | $1,250 a year: the playbook's $250 per account for something that needs new code |
| `max_ruin_prob` | 0.05 |
| `max_outlay` | $2,500, half the opening wallet |
| Study | s = 1, alpha 0.05, B = 2000, blocks 21 and 63, eras 2023-24 and 2025-26, 20 warm-up sessions |

**Falsifier:** if no arm returns `CHANGE`, stop and don't change the grid. If no arm grosses more than the 2.58-tick fee in both eras, close the family.

## Already seen, and open to challenge

- **Data:** none by this pack. Two breakout studies ran on the same MGC file on 2026-12-24 while this one was being designed: `mgc_comex_floor_open_range_breakout_to_settlement_v1` and `mgc_asia_london_comex_session_channel_breakout_v1`. The registry gives no verdicts for them, and nothing here uses their results.
- **Family:** the mandate starts a new family at s = 1. Phase 1 already ran a VWAP overshoot fade on MNQ (`balanced_open_vwap_overshoot_fade_v1`, `KEEP`), and the playbook counts another instrument as the same family. The host should confirm s = 1 before reserving.
- **Hindsight:** the author knows gold rose strongly from 2024 to 2026, which hurts fading rallies. The rule is symmetric and has no direction filter.
- **Grid change:** the stretch levels were first 0.30 and 0.45. The 0.45 arms traded too rarely to pay out, so they were lowered on synthetic bars before any real bar.
- **Holdout:** bars from 2026-08-01 on stay sealed. Phase 3 has no authorized look.
- **Not checked:** the real feed, real MGC slippage, MNQ overlap (the runner reports it) and any C# parity.
