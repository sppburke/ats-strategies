# Development-Slice Cumulative Research Priors (`<= 2023-12-31` ONLY)

> **STRICT DATA BOUNDARY:** This file contains ONLY verified engineering mechanics, data hygiene notes, and closed/open development findings from `2010–2018` full-size `NQ` (`pre_nq`) and `2019–2023` real dual-feed `MNQ` (`dev_train`). It contains **ZERO `2024+` private-exam or holdout data**. Read this BEFORE querying literature or writing code so you never repeat solved pitfalls or closed dead ends.

## 0. How Our Live Alpha Works (Verified Pre-2022 Alpha Anatomy)

Evidence: every stock trade on 2011-2018 NQ ("11-18") and 2020-2021 MNQ, unadjusted and back-adjusted ("20-21 u / nt"). Results are 1 micro, in R of the trade's own stop, after 1 tick per market leg and $1 round trip (2011-2018 costs rescaled to a 195-point yardstick). Full tables: `sr_a01_alpha_anatomy_pre2022/ALPHA_ANATOMY.md` (strictly `<= 2021-12-31`, `2022–2023` unopened).

- **Session move** = (price - 17:01 open) / previous full session's range. `VBreak2` already computes it.
- **In state** = the session move exceeds `0.45` in the trade's direction at the decision bar.
- **Phase mean** = the result averaged over one-minute shifts of the 15- or 30-minute decision clock. It removes the luck of one clock.

### 0.1 `VORB` and `VBreak2` longs are one edge, not two

Once the session has moved more than `0.45` of the previous range, price tends to keep going, mainly upward and mainly between `09:00` and `13:00 CT`. In that state the trigger does not matter. Outside it no trigger has a reliable edge.

| Phase mean: R/yr (mean R, t) | 11-18 | 20-21 u | 20-21 nt |
|---|---|---|---|
| `VORB` in state (28-30% of trades) | +6.9 (+0.13, 2.8) | +16.8 (+0.28, 3.4) | +16.8 (+0.28, 3.4) |
| `VORB` out of state | -5.5 (-0.04, -1.7) | +3.8 (+0.02, 0.6) | +3.0 (+0.02, 0.4) |
| Plain 15-minute range breakout, in state | +6.9 (+0.12, 2.7) | +17.2 (+0.28, 3.1) | +17.1 (+0.28, 3.2) |
| Plain 15-minute range breakout, out of state | -8.1 (-0.06, -2.2) | -3.8 (-0.02, -0.5) | -2.9 (-0.02, -0.4) |

The long edge peaks before `VBreak2` may trade it. The kernel arms at `10:00` (`VB_WINDOW_START`), but `MID_FIRST_FILL` blocks fills until `11:30`. Each clock below is traded alone with the stock bracket, flat `14:30`:

| Long in state, mean R (t) | 09:00 | 10:00 | 10:30 | 11:00 | 11:30 | 12:30 | 13:30 | 14:00 |
|---|---|---|---|---|---|---|---|---|
| 11-18 | +0.22 (2.6) | +0.27 (3.7) | +0.14 (2.2) | +0.17 (2.7) | +0.01 (0.2) | +0.10 (2.0) | +0.03 (0.7) | +0.01 (0.4) |
| 20-21 u | +0.40 (2.5) | +0.54 (3.9) | +0.55 (4.5) | +0.30 (2.7) | +0.18 (1.7) | +0.19 (2.1) | +0.07 (0.9) | +0.06 (0.9) |

### 0.2 Leg budget: R/yr at the live clock (phase mean)

| | 11-18 | 20-21 u | 20-21 nt |
|---|---|---|---|
| `VORB`, long / short / both | +7.1 / +2.2 / +9.3 (+1.4) | +11.7 / +4.9 / +16.6 (+20.6) | +13.6 / +4.1 / +17.7 (+19.9) |
| `VBreak2` long | +7.2 (+4.9) | +19.5 (+13.6) | +18.0 (+13.8) |
| `VBreak2` short | -6.0 (-4.3) | +3.5 (-0.3) | +5.1 (+0.4) |
| Stock | +10.5 (+1.0) | +39.6 (+31.7) | +40.7 (+31.6) |

Leg and stock phase means use different shift ranges (28 and 14 minutes), so they do not add up exactly.

### 0.3 Why it pays, and who pays

- **Not equity drift.** The same long bracket on every day at the same clocks earned `-0.03R`, `0.00R` and `0.00R`. `VBreak2` longs beat it by `+0.10R`, `+0.18R` and `+0.16R`.
- **Likely mechanism:** large orders worked over hours, plus dealers short gamma and leveraged funds, who must trade in the direction of the day's move. The other side is intraday liquidity providers and mean-reversion traders fading an extended session. The slow payoff fits: after 60 minutes `VBreak2` longs still had `+0.08R` (`t 1.8`) and `+0.24R` (`t 3.1`) to come.
- **Why shorts fail:** after an equal down move the path is `1.3` to `2.1` times rougher, so the same `0.20`-yard stop is much tighter. Down signals from `10:00` to `11:30` show no further fall to `14:30` in either era. Later ones do in `20-21` only (`t 2.0`). Buyers are paid for providing liquidity after declines (Hameed et al. 2010).

### 0.4 What does not matter

- `VORB`'s trap fades, anti-candle entry and 60% bar strength: removing any one lowers the phase mean by at most `4 R/yr` (`|t| <= 1.1`). Removing the opening-range stop or the high-volatility target moves the live-clock result by less than `2 R/yr`. The entry rules only soften out-of-state losses.
- `VBreak2`'s VWAP test for longs: dropping it adds `0–7%` more trades and moves `R/yr` by less than `2`.
- The exact bracket. For longs armed at `10:00`, Sharpe stays within `0.81–1.04` (`11-18`) and `2.77–3.02` (`20-21`) from a `0.20`- to a `0.40`-yard stop and from a `1.5R` target to none.
- The `VBreak2` short barrier and its `130`-tick target cap. Barrier `0.45` with a full `2R` target still has a phase mean of only `+2.9 / +3.4 / +4.6 R/yr` (`t <= 0.7`).

### 0.5 Trade and account physics

- The median stop-out takes `30–49` minutes for `VORB` and `VBreak2` longs, and `36–46%` of those stops never saw `+0.25R`. After `+1R` only `5–13%` go on to a full stop, and the final result averages `+0.97R` to `+1.20R`. Breakeven locks have little to save.
- No leg shows drift after its timed exit. `11:15` and `14:30` are not leaving money behind.
- The evaluation is a bet between `-$2,000` and `+$3,025`. A driftless walk passes `39.8%`, stock passed `40% / 44% / 44%`. The median evaluation is over in one or two sessions.
- The `$300` funded cap refused a trade on `8–13%` of funded days (`0.3–0.6%` locked out a `+2R` `VBreak2` long). Removing the cap changed fleet cash by `-$7 / -$495 / -$470` a year (`se $126 / $563 / $575`). Leave it alone.
- Ruin needs success first: a payout unlocks five slots, which then buy about `22` list-price evaluations (`list_223`; `~30` under `half_edge`), failing `13–16` with `0` outright funded blowups.

### 0.6 Rest of the 23-hour session & context gates

Of `271` half-hour cells where stock is flat, `4` agree across eras against `0.8` expected by chance: this edge at `09:00`, two closed overnight effects, and one open question (`15:30` continuation after up sessions — check strictly post-June-2021 after the `15:15–15:30` CME halt ended!). `VIX9D/VIX3M`, `VXN`, `SKEW`, `GEX`, `ZN`, and `ES` states gave `3` hits in `96` tests against `4.4` by chance. Do not build gates from them.

### 0.7 Methodology traps verified

- **Clock luck:** `VORB`'s live clock is the best of 15 in `11-18`. Always quote phase means.
- **Occupancy look-ahead:** "stock is flat" must be judged at the start of a window. Judging it over the whole half hour faked a `09:00` reversal (`t -2.2` to `-2.7`).
- **Rank tests on net R:** a stopped trade loses `1R + cost/stop`, which moves with volatility (`t 1.6 -> t 5.2` artifact on `VBreak2` shorts). Normalize full stops to `-1R` before ranking.
- **CME halt:** CME paused `15:15–15:30 CT` until `2021-06-25`. Post-close results before and after are different markets.
- **Caps:** the `130`-tick cap cuts `VBreak2` short targets to `0.94R` (median) in `20-21` but leaves `2R` in `11-18`. `VORB`'s `1.25R` target is effectively `2R` on `64–81%` of high-volatility trades because the `0.30`-yard stop cap binds first.

## 1. Exact Engine & LucidPro `$50,000` Payoff Mechanics (Verified)

1. **The `$300` funded daily cap does NOT clip open winners:** It only blocks *later* entries that day once realized daily PnL hits `$300`. A `+3R` first trade banks its full profit (`+$400+`) in full.
2. **Wider `1.5R–3.0R` targets beat `0.75R–1.0R` tight targets** on this account contract (verified across `384` combinations + synthetic drift sims even with 50% intraday giveback). However, **uncapped hold-to-close (`15:00 CT`)** without risk control frequently inflates `list_223` / `half_edge` reversal ruin (`p_ruin > incumbent`).
3. **Stock trades on `92.4%` of cash sessions** (flat all day on only `7.6%` of days), and an account holds **at most one position at a time**. Any composite add-on entering `10:00–15:00 CT` — or holding an earlier morning position past `11:25 CT` (`exit_m > 1105`) — collides with and displaces stock `VBreak2` longs (`+34..+43 R/yr` in `2020–2023`, Sharpe `3.4`). **Critical pre-2019 blind spot:** `2011–2018` `pre_nq` CANNOT price `VBreak2` long displacement because `VBreak2` longs earned only `+7.4 R/yr` in `2011–2018` vs `+34 R/yr` in `2020–2023`! Therefore ANY morning sleeve designed on `2011–2018` alongside stock MUST flatten by `<= 11:25 CT` (`exit_m <= 1105`) by construction! Also note: in `MODE = "standalone"` with `EVAL_MODE = "same"`, a plain standalone copy of stock gains `+$168..+$217/yr` on `measured_1` purely because generic `VORB` uses `VBreak2` slippage; judge `measured_1` deltas net of that artifact.
4. **Exact stock rules & tick-cap scaling:** Stock `VORB` targets `1.25R` on high-volatility opens only when uncapped (the `0.30`-yard stop cap makes the effective target `2R` on `64–81%` of high-vol trades; `11:15 CT` exit); stock `VBreak2` longs target at most `2R` (`14:30 CT` exit). Stock's native stop/target tick caps make `VBreak2` short `130/160 = 0.8125R` at a `200`-pt yardstick (`~0.94R` median in `2020–2021`) versus `~2.0R` at low `2011–2018` volatility (`yard ~ 40–70` pts).
5. **Ranking `2011–2018` `pre_nq` accurately:** At `2011–2018` index levels (`2,500–7,000`), fixed fees and the 40-micro ceiling cause stock to reach a payout in only `~3–9%` of simulated years (fleet cash sits near `-$1,068/yr` — three eval fees plus server cost — for almost every strategy). On `2011–2018`, rank candidates by **1-micro net `R`/yr (rescaled to `yard ~ 195` pts via `research_lab.one_micro_report(..., rescaled_yard_pts=195.0)`, which rescales BOTH fees and slippage consistently), Sharpe, profit factor, and positive years (`>= 6/8`)** — NOT raw unscaled `2011–2018` fleet cash! (You can also rescale each historical day to `yard = 195` pts to run diagnostic `2011–2018` fleet checks.)
6. **Statistical power, stock leg budget, daily `R` velocity & fair delay-gate calibration on `2020–2023`:** Stock `incumbent_v9` averages `~$2,078/yr` (unadjusted) / `~$2,379/yr` (back-adjusted) with daily 1-micro Sharpe `~2.6–2.7` (`2.5` trades/day × `+0.10R` = **`+0.25R/day`**, vs `0.38` delay-averaged Sharpe in `2011–2018`, `1.30–1.40` in `2020–2021`, and `3.24–3.39` in `2022–2023`). **Exact `2020–2023` stock leg budget (unadj / nt `R/yr`):** `VORB` long `+10.7 / +12.0`, `VORB` short `+15.7 / +16.3`, `VBreak2` long `+34.4 / +34.4`, `VBreak2` short `+3.1 / +4.1`, total `+63.9 / +66.8` (vs `2011–2018` `pre_nq`: `+7.1 / +2.1 / +7.4 / -6.0`, total `+10.5`, and `2020–2021`: `+11.7 / +4.9 / +19.4 / +3.5` unadj and `+13.6 / +4.1 / +17.9 / +5.0` nt). **ALWAYS price any dropped or displaced stock leg at its `2020–2023` value before opening holdback!** On `2020–2023`, `1 R/yr ≈ $105/yr` of fleet cash (paired SE `~$1,150/yr`, so `p <= 0.04` requires `~$2,000/yr` or `~+19 R/yr` net of displaced legs); on `2020–2021`, `1 R/yr ≈ $60–$70/yr` (and dropping `VBreak2` shorts costs `-$406..-$568/yr`, so a `VBreak2`-short replacement needs `~+22..+24 R/yr` over stock to clear `+$1,000/yr`). Because only one account trades until the first payout settles, **total `R`/day (`r_per_day`)** drives LucidPro fleet cash — higher `mean_r` with too few trades (`0.18–0.22R/day`) loses to stock! Adding extra trades blindly to stock also inflates `list_223` ruin (`4x–7x` stock when ruined paths unlock all 5 accounts after 1 payout and burn ~20 evals). **Fair surgical-upgrade delay rule:** delaying a standalone copy of stock `VORB`+`VBreak2` entries by `+1` bar costs `~$520–$938/yr` against undelayed stock. `private_exam` and `research_lab.verify_candidate_full` apply a **two-part fair delay check** when a `standalone` strategy preserves exact unmodified incumbent `(day, dec_m, sleeve, side)` entry timestamps: (a) every *brand-new* entry (`sleeve >= 4` or non-incumbent entry) shifts `+1` bar against **undelayed** stock, AND (b) shifting **every** entry `+1` bar on both candidate and stock must still keep candidate `> $0` and beat `+1`-bar-delayed stock (`delay_symmetric`). (Note: standalone rebuilt `VORB` trades are still priced at `VBreak2` slippage under `measured_1`.)
7. **Single-arm lock maximizes private-exam power:** Lock **ONLY `1` primary arm** (at most `2`) in `REGISTRATION.md` + `strategy.py` (`PARAM_GRID`). Keep all ablations in `RESULT.md`.
8. **Use `harness.research_lab` immediately** instead of writing custom boilerplate (`one_micro_report`, `screen_dev_train`, `verify_candidate_full`, cached stock baseline!).
9. **Optional causal dynamic exits & conviction risk scaling (`optimizer.EXTENDED_GENERIC_EVENT_COLUMNS`, 10-column events):** Return `(day, dec_m, sleeve, side, stop_ticks, target_ticks, exit_m, be_trigger_ticks, trail_ticks, risk_scale_bps)` whenever a mechanism needs bar-close breakeven locks, trailing stops, or per-trade downward risk scaling (`1..10000` bps = `0.01%..100%` of contractual risk). Every stop ratchet runs strictly at completed bar `m` close effective on bar `m + 1` (1-to-1 NinjaTrader 8 `Calculate.OnBarClose` `ChangeOrder` parity, unshifted under `half_edge`, independently audited across `10,315` fills with `0` mismatches). **Critical funded sizing quirk:** at the opening `$2,000` funded room, integer sizing is `floor($150 * scale / stop$)` with a `1`-micro allowance while `stop$ <= $400 * scale` — once `1` micro already consumes the budget (e.g. high-vol `2022` days), downward `risk_scale_bps` behaves like a binary on/off switch rather than smooth scaling (evaluations scale smoothly).

## 2. Verified Data Hygiene & Context Quirks (`<= 2023-12-31`)

- **Quarterly roll gaps on unadjusted bars (`unadj_train` & `pre_nq`):** Prior-close-to-open jumps can be `28–212` points on quarterly roll dates. Always compute daily indicators from **within-session** prices (`close[d, m] - open[d, m0]`) or explicitly mask roll days (`|open_gap| > 3 * yard`).
- **Pre-June-2021 CME daily trading halt (`15:15–15:30 CT`):** Before late June 2021, CME paused equity futures `15:15–15:30 CT`, so no bars exist in that window and a `15:30` exit fills on the reopening bar. Keep cash-session exits at `<= 15:00–15:15 CT` (`exit_m <= 1320` or `1335`) unless explicitly modeling the reopen.
- **`eod_vixtlt` is empty in `2019–2023`:** CBOE launched `VIXTLT` in `2024`; use `cross_zn_1m` / `cross_zt_1m` realized volatility or `eod_vxn` / `eod_vix9d` / `eod_vix3m` / `eod_vix6m` / `eod_skew` instead.
- **Macro calendar quirks:** `2020-03-18` (cancelled emergency FOMC meeting) is flagged in `is_fomc`, and some `CPI`/`PPI`/`GDP`/`RETAIL_SALES` dates include secondary revision releases.
- **Pre-2019 `NQ` (`load_pre2019_nq_grid()`):** `2,199` sessions (`2010-06-07..2018-12-31`, `2010` warmup, `2011–2018` scored). Roughly `13%` of early sessions lack `VORB`'s `08:31` reference bar, shortened sessions are inferred from the last observed bar, and some sessions lack a `15:45 CT` bar (cap scheduled exits at `<= 1350` / `15:30 CT` or `min(last_finite_bar, 1365)` on `pre_nq`).
- **Physical `README.md` isolation:** `--mode=agent --dev-train` physically excludes `research-harness/README.md` so post-2023 summary tables stay outside your sandbox. Rely strictly on `PLAYBOOK.md`, `DEV_TRAIN_PRIORS.md`, `harness/context.py`, and your `<= 2023-12-31` feeds.

## 3. Closed Dead Ends (Do NOT Re-Test Equivalent Rules)

| Closed Mechanism | Scope Tested | Exact `<= 2023-12-31` Failure Evidence |
|---|---|---|
| Pure OHLCV `07:30 CT` macro impulse & `08:30–09:00 CT` opening drives/fades | `2019–2023` (`600+` trials) | Failed `half_edge`, `track2_4tick`, and internal odd/even holdback (`+$101/-$39/yr`) |
| Overnight equity premium (`18:00–08:25 CT`), `02:30–07:00` `F5`, Tokyo ORB, `05:00` overnight fade `F` | `2011–2023` (`1,000+` trials) | Overnight drift vanished in `2023`; failed `2022–2023` holdback (`-$120/-$99`, `-$2,224/-$2,107`) and tripped `$300` funded cap |
| Prior-day High/Low sweeps, post-open gap continuation/rejection (`09:00–14:30`), intraday compression boxes, calm false-breakout traps, VWAP pullbacks | `2019–2023` (`~12,000` cells) | All collapsed on untouched `2022–2023` holdback or displaced `~$3,000–$4,000/yr` of `VBreak2` |
| Zarattini noise-area boundary breakout (`Z`) | `2011–2023` (`800+` trials) | Clock-phase artifact (`+$669 -> -$58` on `+5m` shift); collapsed `+0.28R -> ~0R` in `2022–2023` |
| Tight stops (`< 0.12*yard`) & tight `0.75–1.0R` targets on stock entries | `2011–2023` (`1,100+` trials) | Tight stops exploded `list_223`/`half_edge` ruin (`3×–7×` stock); tighter targets earned less cash |
| Static & adaptive `ZN`/`ZT` Treasury directional rate shocks, `MNQ–ES` divergence, `12:00 CT` auction sleeve | `2019–2023` (`300+` trials) | `2020–2021` flight-to-safety (`corr=-0.17`) vs `2022–2023` inflation flip; adaptive shock collapsed `+0.42R -> -0.04R` |
| Official Macro/FOMC calendar rules & rising CME OI filter on `VBreak2` | `2019–2023` (`79` trials) | Pre-FOMC absent; `8` FOMC days/yr too sparse (`~$416/yr` max); rising OI lost `-$726..-$908/yr` |
| `QQQ` 1m signed aggressor order flow (`OFI`) & `BBO-1M` spread/depth/quote-count filters | `2019–2023` (`463` trials) | Zero `+1`-bar delay edge `5m–2h` (below `2.5`-pt cost); flow-confirmed breakouts lost `-$1,000/yr` |
| Cash-session Internal Bar Strength (`IBS`) reversal & `08:30–08:45` post-selloff opening rebound | `2011–2023` (`31` trials) | `IBS` effect is overnight (`t=2.9` vs `t=1.2` cash); opening rebound flipped `+0.165R -> -0.07R` (`-$290/-$433/yr`) |
| Positive-gamma dip buying, live intraday `VXN`/`VVIX` breakout gating, Third-Friday-only OpEx | `2019–2023` | Positive-gamma dip `-0.14R`; `VXN`/`VVIX` no separation; Third Friday `2020–2021`-only (`-$42/-$76` in `2022–2023`) |
| Dropping `VORB` shorts | `2019–2023` | Lost `-$2,528 / -$2,574/yr` in `2022–2023` — keep `VORB` shorts! |
| Dropping ALL `VBreak2` shorts blindly | `2011–2023` (`23` configs) | Lost `-$43..-$504/yr` on `2020–2023` (`+$700/yr` per micro earned on high-vol days hidden by unweighted `0R` mean) |
| Static cleared-gap `VORB` hold to `14:30 CT` | `2011–2023` (`23` configs) | Real trade-by-trade edge (`11/12` yrs, `+$870/+$794/yr`), but static holding displaced `+$1,005/+$941/yr` of `VBreak2` longs |
| 90-min Donchian breakout + large-overnight-move gate | `2010–2023` (`100` trials) | Failed untouched `2020–2023` (`-$790/-$763/yr`, `4–7/11` cells worse ruin); overnight gate flipped sign after 2018 and channel edge shrank `$14 -> $3` |
| Time-of-day Relative Volume (`RVOL`) & prior-day volume gates on `VORB`/`VBreak2` | `2010–2023` (`137` variants) | All 3 frozen arms lost to stock (`-$159/-$98/yr`, best `$332/$947`, `p = 1.00`, worse ruin); weak-vol short skip reversed on `2011–2018`; normal-vol `VORB` had zero effect in `2020–2023`; 30m price move (`+0.08R`) crowded out `VBreak2` longs |
| Full-replacement 2-sided expansion engine dropping `VORB` shorts & `VBreak2` longs | `2010–2023` (`3,075` trials) | Positive in all 12 yrs (`+45` / `+82` / `+46 R/yr`), beat stock `+$3,084/+$3,527` in `2020–2021`, but failed `2022–2023` (`-$4,850/-$5,075/yr`, pooled `-$1,577/-$1,734`) because it discarded stock's two best legs (`VBreak2` longs `+43 R/yr`, `VORB` shorts `+24 R/yr`) and its own short leg had `~0R` OOS |
| Delayed standalone dynamic-exit stock rebuilds (without delay-invariant alpha) | `2010–2023` (`300+` trials) | Undelayed dynamic exits on stock entries gained `+$760..+$1,240/yr` in `2020–2021`, but `+1`-bar delay turned ALL tested standalone rebuilds negative (`-$408..-$960/yr`) |
| Standalone 8/32/128 EMA pause-after-3-impulse trend + `1R` BE / `1.25R` trail / `4R` target | `2010–2023` (`21` trials) | Trailed stock `-$4,100/-$4,249/yr` on `2022–2023` (`-$2,253/-$2,208` pooled, `p = 1.0`), low `0.18–0.22 R/day` velocity, `solvency_all_ok = False` in `50/64` cells (`list_223` ruin `0.070%` vs `0.019%`) |
| Morning `09:15–11:00 CT` `gex_near7_m < 0` / `VIX9D >= VIX3M` composite momentum | `2019–2023` (`300` trials) | Earned `+$1,432/+$1,459` in `2020–2021` (`0` `VBreak2` displacement), but collapsed in `2022–2023` (`-$1,476/-$1,282`, pooled `-$85/-$69`, `p = 1.0`): short add-on lost `-15.4/-14.6R` and displaced `+19.2/+18.6R` of winning `VORB` |
| `14:00–14:30` single-shot `H`, `14:15–14:55` `T`, HAR-RV `risk_scale_bps` standalone `S`/`R` | `2010–2023` (`98` trials) | `H` too sparse (`11–13` fills, `-$25/-$104`); `T` (`+$339/+$446` design) flipped to `-$2/-$101` in `2022–2023` (`+$167/+$140` pooled); HAR scaling & ratchets underperformed static full-size on `G`; standalone `S`/`R` failed `+1`-bar delay |
| 5-day losing-week (`W`) & 15-day drawdown (`D`) breakout asymmetry (`Hret`, `add30_W`) | `2010–2023` (`93` trials) | `W` expansion long asymmetry (`+0.114R` `2011–2018`, `+0.150/+0.170R` `2020–2021`) vanished in `2022–2023` (`-0.030/-0.012R`, 90% CI spans 0); both frozen arms failed `2022–2023` (`Hret`: `-$1,623/-$1,360`; `add30_W`: `-$1,460/-$1,324`; pooled `-$301..-$492`, `p = 1.0`) |
| `VORB` long `1R` BE lock + `11:30 CT` exit (`B1`) & 80 single-leg pre-2019 stock exit tweaks | `2010–2023` (`85+` trials) | `B1` did NOT reproduce doubled `VORB` longs (`+7.1 -> +7.0` `11–18`, `+11.8/+13.7 -> +11.3/+12.7` `20–21`); across 80 one-at-a-time exit changes on stock legs in `2011–2018`, best added `+6.4 R/yr` (`t=1.8`) |
| Stacked 5-param `VBreak2` short `3R` + quiet-skip (`1.0` morning / `0.8` regime) + `14:30–15:10` sleeve (`F02`) & composite `14:30–15:10` | `2010–2023` (`144` rows + `141` R-tables) | Failed `solvency_all_ok` (`half_edge` L63 ruin `4–8` vs stock `1–2` on all 3 seeds; `list_223` & `track2_4tick` ruin violations on seed 2042); `3R` short targets hurt `2011–2018` and raised ruin; `quiet_morning=1.0` deleted `93%` of `2022–2023` `VBreak2` shorts; `14:30–15:10` alone lost `-7.0 R/yr` on `2011–2018` ungated, was flat (`-$35/-$50`) in `2022–2023`, and pure composite exploded `list_223` ruin `4x–6x` |
| Morning `08:45–11:30` expansion long (`k ~ 0.7`, flat `15:00`) replacing `VORB` longs + expansion-filtered `VBreak2` shorts (`F03`) | `2010–2023` (`853` design trials) | Designed strictly on `2011–2018` (`+28.7 R/yr`, Sharpe `1.02`, `p=0.011`) then failed untouched `2020–2023` (`-$1,468 / -$1,596/yr`, `p=1.0`) because holding past `11:30 CT` blocked `116–119` `VBreak2` longs (`-10.4 R/yr`); session-open `08:45` displacement longs were mostly overnight gap entries (`12.2` of `14.2 R/yr`) |
| Intraday exhaustion / VWAP-distance fades, volatility-compression breakouts (`NR4`/`NR7`/5-of-20d/Keltner), and pullback entries (`25/40/60%`, VWAP touch) (`F04`) | `2010–2018` (`~400+` design cells) | Exhaustion fades falsified (`16/131` positive, morning `1/43`, best `+2.0 R/yr`, `t=0.9`); compression non-monotone (`NR4` `+0.19R` vs `NR7` `+0.06R`, 5/20d range `0.00R`, Keltner `-4.3 R/yr`); deeper pullbacks strictly underperformed buying the breakout (`+13.7` vs `+18.5 R/yr`) |
| Morning cash-open stretch (`0.25` yard, `08:45–10:45`, flat `11:25`) + post-outsized-day stand-down (`> 1.5` yard) replacing `VORB` + `VBreak2` shorts (`F04`) | `2010–2023` (`558` trials) | `+24.6 R/yr` (`48/48` stress cells) in `2011–2018` collapsed to `+5.1/+4.0 R/yr` in untouched `2020–2023` (`-$2,571..-$3,103/yr`, `p=1.0`, negative in both halves and all 32 stresses, 12 ruin violations); dropped `VORB` cost `+26.4/+28.3 R/yr` |
| Morning signed-jump / semivariance (`SJ`) filter on `VBreak2` shorts (`F05`) | `2010–2021` (`~120` cells; `2022–2023` unopened) | `+10..+12 R/yr` over stock on `2011–2018`, but `2020–2021` gain (`+$902` peak) was a 5-min sampling-phase artifact (`+14 -> +3 R/yr` on `+-1m` grid shift). Phase-free average: `-$241..+$645/yr`, `p >= 0.17`, vanishes on `+1m` entry delay |
| Afternoon `VBreak2`-short replacements: midday box, VWAP loss, post-`13:00` flow, 5m jump continuation, smooth low-jump trend, late longs (`F05`) | `2010–2018` (`112` cells) | Best leg `+4.7 R/yr` (`t=1.4`, longs all negative); 10-feature out-of-year ridge ceiling `+11.6 R/yr` (`t=1.3`) across the freed afternoon |
| `12:30 CT` downside-jump short (`F05`) | `2010–2021` (`52` cells) | Clock artifact: `+$343..+$660/yr` at `12:30`, drops to `-$185..+$211` at `12:35` and `-$446..-$245` at `13:00` |
| `VORB` short `1R` breakeven lock (`F05`) | `2010–2021` | `8/8` years on `2011–2018` (`+2.6 R/yr`), then `-0.2/-0.3 R/yr` (`-$126..+$14/yr`) on `2020–2021`; no ruin benefit (`list_223` `6` vs stock `3`) |

## 4. Verified Pre-2024 Component Bank & Methodology Rules

> **Anti-Overfitting & Clean Synthesis Protocol:** Keep **STRICTLY `<= 2` TOTAL free parameters** across the entire strategy (never stack 5 tuned thresholds!). Require **strict `solvency_all_ok == True` across all 3 seeds (`L21` and `L63`)**, **per-`(sleeve, side)` causality**, and **zero `VBreak2` long (`11:30–14:30 CT`) or `VORB` (`09:00–11:15 CT`) displacement by construction** unless the replacement explicitly beats the displaced leg's `2020–2023` budget (`VORB` `+27 R/yr`, `VBreak2` long `+34.4 R/yr`)! Always average realized-variance / sub-sampled intraday features across all clock phases (or test `+-1m` sampling shifts immediately) before trusting any signal.

1. **Top 3 Alpha-Anatomy-grounded hypotheses (`sr_a01_alpha_anatomy_pre2022`, `<= 2021-12-31` design, `2022–2023` unopened):**
   - **H1 (F06 — highest priority, ZERO new params):** Trade the unified `0.45` session-move state, not the trigger — allow `VBreak2` longs to fill from `10:00 CT` (`VB_WINDOW_START`, removing the `11:30` block; `+4.7 / +9.5 / +8.0 R/yr`, `t=2.4..2.7` phase mean solo!) and optionally gate `VORB` directionally to `side * session_move > 0.45` (`+11.1 / +8.4 / +7.6 R/yr`, `+$1,061..+$1,523/yr` in `2020–2021`; dropping `VBreak2` shorts in evaluations only on top of the combined H1 variant raises eval pass rate `44% -> 63–64%`, `+$1,333..+$1,845/yr`).
   - **H2 (F07 — post-close continuation falsifier, 1 param):** `15:30 -> 15:45 CT` long after `session_move > +0.45` (`0.10`-yard stop, no target; zero collision with stock; `+7.3 / +10.3 / +10.7 R/yr` across `2011–2018` and `2020–2021`, mostly while the `15:15–15:30` CME halt was active; **MUST falsify strictly on post-`2021-06-25` non-halt sessions** where initial `34` trades averaged `-0.05R`!).
   - **H3 (F08 — two-sided morning state leg replacing `VORB`):** 30-min closes `09:00–11:00 CT` on directional `side * session_move > 0.45` + VWAP, flat `11:25 CT` (`exit_m <= 1105`, zero `VBreak2` collision; phase mean `+17.2` vs `+1.4` `11–18`, `+18.8/+18.1` vs `+20.6/+19.9` `20–21`; short side weak).
   - **Closed by Anatomy (`sr_a01`):** `VIX9D/VIX3M`, `VXN`, `SKEW`, `GEX`, `ZN`, and `ES` context threshold gates (`3/96` vs `4.4` chance), removing the `$300` funded daily cap (`-$7/-$495/-$470/yr`), and raising `VBreak2` short barrier to `0.45` / uncapping `130` ticks (`+2.9/+3.4/+4.6 R/yr` phase mean, `t <= 0.7`).
2. **Surviving low-DOF clues (`<= 2023-12-31`, component-only — none strong enough solo):**
   - **Moderate low-volatility `VBreak2` short filter (`B2`):** Positive across `2011–2018` (`+17.6 R/yr`, Sharpe `0.75`), `2020–2021` (`+$463/+$665`), and `2022–2023` (`+$601/+$371`) while cutting `half_edge` ruin below stock — **must stay simple (`1` threshold keeping `>= 30–50%` of high-vol shorts, NOT `93%` deletion and ZERO `3R` target inflation!)**.
   - **Non-displacing post-`14:00` retry sleeve (`G`, `14:00/14:10/14:20 -> 14:30`):** Positive in both `2020–2021` (`+$146/+$279`) and `2022–2023` (`+$418/+$290`, `0%` base ruin, `16/16` neighbors, `8/8` clocks, `+1`-bar delay positive), too small solo (`~36` trades/yr).
   - **Weak `VBreak2` short conditioning clues (`F05`, `<= 2021-12-31` only):** Taking `VBreak2` shorts after a winning `VORB` short (`+12.6 R/yr` `2011–2018`, `+$84..+$221/yr` `2020–2021`, delay-sensitive) and phase-free morning `SJ < -0.25` (`+$372..+$645/yr` `2020–2021`).
   - **Untested after 2018 (`F04` note):** Breakouts after inside days (`+0.31R`, `8/8` years `2011–2018`, `~25` trades/yr -> `<= +8 R/yr` ceiling solo) and isolated post-outsized-day stand-down (`> 1.5` yard prior day).
