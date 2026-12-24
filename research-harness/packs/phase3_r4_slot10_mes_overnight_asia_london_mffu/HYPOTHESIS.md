# MES overnight drift after a weak US close, MyFundedFutures $50K

Status: design only. No market bar has been read. Mechanism `mes_weak_start_asia_europe_overnight_drift_mffu_v1`, family `mes_overnight_asia_london_mffu`, phase 3, standalone, `B=2000`.

## Pre-reservation timing correction applied (before any real bar was read)

1. **Windows aligned directly to Boyarchenko, Larsen and Whelan's Eastern-Time evidence (shifted back 60 minutes before reservation).** Their significant Asian hour (`20:00-21:00 ET`, Table V `t = -4.2`) is `19:00-20:00 CT`, covered by Asia window `19:00-20:30 CT` (`m = 120 -> 210`). Their headline European drift hour (`02:00-03:00 ET`, Table I `t = +7.1`, plus half of `03:00-04:00 ET`, Table V `t = -6.0`) is `01:00-02:30 CT` (`m = 480 -> 570`).
2. **Effect-size realism.** At the paper's own hours, a one-standard-deviation sell-off implies roughly 8 ticks across the two windows, whereas 50%–81% synthetic `CHANGE` power at `B=2000` requires roughly 18–20 ticks per window; `KEEP` remains the expected outcome unless conditional selling-pressure drift on MES exceeds the unconditional average.
3. **Cross-instrument disclosure.** Prior overnight drift was tested on MNQ (`s=7, 8, 11`). Under the shared-family registry this Phase 3 MES family reserves cleanly as `s=1, alpha_1=0.05`, and the synthetic power table also verifies the `s=2` (`alpha=0.0167`) threshold (`13/16` unchanged).

## Mechanism

Investors who sell into the US close need someone to take the other side at once. Market makers do, and carry the inventory until new buyers arrive overnight. They are paid with a price below fair value that recovers as the inventory is passed on (Grossman and Miller 1988). Sellers keep paying because they want to be out before the close. The recovery is stronger after sell-offs than after rallies, so the rule only buys.

| Source (library id) | What it reports | CT |
|---|---|---|
| Boyarchenko, Larsen, Whelan (`403276`), 1998-2020 | +1.48 bp per day at 2:00-3:00 ET, t = 7.1 | 01:00-02:00 |
| same, Table I | +0.35 bp at 3:00-4:00 ET (t = 1.3), -0.08 bp at 4:00-5:00 (t = -0.3) | Europe window |
| same, Table I | +0.05 bp at 21:00-22:00 ET (t = 0.3), -0.03 bp at 22:00-23:00 (t = -0.2) | Asia window |
| same, Table V, slope on the closing imbalance | -17.9 at 3:00-4:00 ET (t = -6.0): about +1.2 bp for a one-sd sell-off | Europe window |
| same, Table V | -6.7 at 20:00-21:00 ET (t = -4.2), then -2.1 (t = -1.0) and +2.4 (t = 1.7) | 19:00-20:00, then the Asia window |
| Bondarenko and Muravyev (`c6e4aa`, `edcbec`) | Four hours around the European open earn the whole average market return, 2004-2018. They credit uncertainty resolution, not inventory | |
| Baltussen, Terstegge, Whelan (`841d9c`, 2024 version) | Index futures drift up into the third-Friday open and reverse after it, because of option settlement. About 12 nights a year have this second cause | |
| Lou, Polk, Skouras (`caa710`) | Overnight and intraday returns belong to different investor clienteles | |
| Kaminski, Lo (`6e7778`) | On a random walk a stop always lowers expected return | |

So the Europe window has conditional support and no unconditional support. The Asia window has neither. The July 2026 Liberty Street note on the drift flattening after 2021 is not in the library, so it was not checked. If it is right, the effect in both eras here is smaller still.

The signal is also a stand-in. The paper sorts on signed volume in the last hour before 16:15 ET. This rule uses the price move after 16:00 ET, because the bars carry no trade direction.

## Rule

- `D`: the move from 15:00 to 16:00 CT in the last full session, plus the move from the 17:00 open to 19:00 CT, in ticks. The 16:00-17:00 halt is skipped because the unadjusted feed changes contract there.
- Trade when `D <= mean(D) - discount * mean(|D|)` over the previous 20 sessions.
- Buy one position per window: Asia, decided at 19:00 and closed at 20:30 CT (`20:00-21:30 ET`). Europe, decided at 01:00 and closed at 02:30 CT (`02:00-03:30 ET`). Each fills at the next bar's open.
- Stop: 0.4 times the average 17:00-02:30 CT range of the previous 20 sessions, held between 48 and 76 ticks ($60 to $95). No target. The evaluation adds its own.
- Sessions missing a bar at 19:00, 20:30, 01:00, 02:30 or 15:00 CT are dropped before any indicator is built.

| Arm | `discount` | Expected |
|---|---:|---|
| `below_average` | 0.0 | About 125 nights a year, smaller edge per trade |
| `deep_discount` | 0.5 | About 87 nights a year, larger edge per trade |

`discount` is the only free parameter. A deeper discount must trade less often and earn more per trade.

Both windows close by 03:30 CT, four hours before CPI and payrolls and five before the US cash open. European releases, such as the PMIs, do fall inside the Europe window. For three or four weeks a year the clocks are out of step and Europe opens at 03:00 CT. Tokyo keeps no summer time, so in winter the Asia window covers half an hour of trading and then its lunch break.

## Stakes

- Wrapper: three MyFundedFutures Rapid EOD accounts, no funded day cap, $1.90 round trip. Baseline: no trade.
- `delta_min` $900 a year, `max_ruin_prob` 0.05, `max_outlay` $4,500, matching the two earlier MES studies on this firm.
- Eras: 2020-2023 and 2024 to July 2026. That is 6.6 years, not 7.
- **Falsifier:** any verdict other than `CHANGE` ends the idea. So does `deep_discount` earning less per trade than `below_average` in either era, whatever the verdict.

## Already seen

This is not a clean sample. MNQ moves closely with MES, and these MNQ studies used the same dates:

- `s=7` European cash-open repricing, negative.
- `s=8`, which found positive overnight drift after down days in both eras. So the sign on a close cousin was known before this design.
- `s=11` overnight inventory drift after down days, 23:00-03:00 CT: +$878 and -$11 a year. `KEEP`.

Four MES day-session studies also returned `KEEP`. The sibling MGC overnight study is still open in the registry, so its synthetic power is not evidence about markets.

## Synthetic power

Every replicate runs the harness's own scorer at `s=1`, `B=2000`, with every gate on. `CHANGE` means the arm passed `half_edge`, `stress_fee`, `track2_1x` and `track2_2x` in both eras, and the base gain in both eras at both block lengths.

| World | Ticks per window (at index 5,000) | `CHANGE` | 95% interval |
|---|---:|---:|---:|
| No edge | 0 (0 bp) | 0 of 9 | 0% to 30% |
| Published size | 3 (1.5 bp) | 0 of 8 | 0% to 32% |
| Slow: the main drift spread evenly over 20:00-03:30 | 8 (4 bp) | 0 of 4 | 0% to 49% |
| Weak | 12 (6 bp) | 0 of 4 | 0% to 49% |
| Middle | 16 (8 bp) | 1 of 12 | 2% to 35% |
| Main | 20 (10 bp) | 13 of 16 | 57% to 93% |
| Strong | 24 (12 bp) | 2 of 2 | 34% to 100% |
| Main, with a second stop width (2x2) | 20 (10 bp) | 2 of 4 | 15% to 85% |

- **The design needs about 20 ticks per window.** The 50% point lies between 16 and 20. At the published effect size it finds nothing.
- **`half_edge` is the gate that stops it.** The funded accounts start at one or two micros, so a halved edge rarely reaches a first payout within the year.
- The main result holds at the second-study threshold of 0.0167: 13 of 16.
- 2x2 against two arms, on the same 4 seeds: 2 against 2 reached `CHANGE`. Neither did better, and two arms cost half the comparisons, so the study registers two.
- `stop_frac` was picked on synthetic bars from 0.4, 0.5, 0.6 and 0.7. The value 0.4 left the most `half_edge` cash in both eras at every edge tried, because a tighter stop allows more contracts.
- About two thirds of synthetic stops sit on the 48-tick floor. At a 20-tick edge the `half_edge` shift is then about 21% of the stop, just over the mission's 20% limit. In `deep_discount`, which earns about 26 ticks, it is 27%.
- The reserved study was also run end to end through the unmodified `run_prop_study`, with a throwaway registry and `primary_grid=None`. Its output matched the scorer byte for byte (20,580 bytes, verdict `CHANGE`, not actionable).

Assumptions, none fitted to MES data: volatility of 2.9, 4.2, 9.5 and 4.0 ticks per minute for the evening, the European morning, the US day and the last hour, a persistent volatility level, fat tails, and a drift proportional to the size of the sell-off. Wider real ranges would mean fewer contracts and less power. For speed each holding window is scored as one bar, which changes no trade by more than a tick. Worlds other than the main and strong ones are screened on part of the gates first, which cannot change a `CHANGE` count. Rows and summary are in `reports/`.

## Limits on any result

- `PROVISIONAL_PARTIAL_CONFIRMATION`: the second MES feed starts on 2025-05-21, so 2020-2023 has no independent check.
- `PROVISIONAL_INCOMPLETE_NEWS`: the firm's calendar lists no CPI or payrolls before December 2026. Every trade here closes four hours before those releases.
- Either label blocks an actionable `CHANGE`. The best possible outcome is a reason to collect forward data.
- Overnight slippage on MES has not been measured. The stresses assume one and two ticks a side.
- The evaluation fee is a provisional promotional price.
