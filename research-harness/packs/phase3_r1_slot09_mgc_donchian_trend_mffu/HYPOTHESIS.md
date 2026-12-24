# Can a gold breakout persist across London and COMEX?

**Preregistration for Phase 3, slot 9.** A close beyond the range established before a regional opening may reflect persistent hedging demand. Buy upside breaks and sell downside breaks in Micro Gold. Hold the remaining trend without a profit target. Test whether the entire evaluation-to-payout cycle earns enough bank-settled, after-tax cash to justify the risk.

**Power is low under the proposed model.** No modest-drift history cleared the economic checks, despite positive mean gross returns per trade. Even at three times that drift, only 2 of 24 histories passed the full statistical decision. An adverse result would weigh against this account design but would tell us little about the existence of a small gold trend effect.

| Design | Fixed choice |
|---|---|
| Mechanism | `mgc_asia_london_comex_session_channel_breakout_v1` |
| Family | `mgc_donchian_mffu_trend`, zero prior trials, expected `s = 1`, `alpha_1 = 0.05`. The host assigns the counter. |
| Wrapper | Standalone MGC on MyFundedFutures Rapid EOD $50K, preset 21, three slots, 30 micros maximum per account, `no_trade` baseline |
| Primary feed | `phase3/mgc_nt_backadj_dev_2023_20260731.parquet`, back-adjusted, COMEX metals calendar, one-minute closes, $0.10 per tick, $10 per point, $1 per tick per micro |
| Diagnostic feed | `mnq_unadj_dev_2019_20260731.parquet`, incumbent only |
| Eras | The installed `prop_bridge.GOLD_ERAS` enforces `era_2023_2024` (2023-05-14 through 2024-12-31) and `era_2025_2026` (2025-01-01 through 2026-07-31). It rejects the alternative 2022–23 and 2024–26 split in the brief. The pack inherits the bridge definitions. |
| Sampling | Warm up each screened feed independently for 40 sessions. Synthetic MGC has 831 calendar sessions and 383 / 408 scored sessions. Real counts depend on endpoint coverage. |

## Who would pay and why

- Dealers facing inventory limits and hedgers adjusting exposure can pay for immediacy when a new region becomes active. A short-gamma dealer also needs to buy into rises and sell into declines. Persistent adjustments could push price farther after the first break. [Moskowitz, Ooi and Pedersen (2012)](https://www.sciencedirect.com/science/article/pii/S0304405X11002613) document futures trend persistence over months and identify hedgers as counterparties. [Baltussen et al. (2021)](https://academicweb.nd.edu/~zda/intramom.pdf) link intraday continuation to hedging demand. Neither study tests this MGC rule.
- The AM and PM London gold fixes can concentrate orders within the two entry windows. [Hauptfleisch, Putniņš and Lucey](https://www.pure.ed.ac.uk/ws/files/82358957/GoldILS_JFutMkt_Forthcoming.pdf) find substantial COMEX price discovery and only modest effects from the fixes on its location. Electronic trading may already absorb the information. A liquidity shock followed by a reversal would make this rule lose.
- The read-only library queries covered commodity trends, gold fixing order flow and volatility-scaled breakouts. Local references include `2012_Time-Series-Momentum__5115fb`, `2021_Hedging-Demand-and-Market-Intraday-Momentum__623ba8`, `2015_Who-Sets-the-Price-of-Gold-London-or-New-York__c7ca06`, and the Donchian examples in `nd_Quantitative-Trading-Systems__22655b`, p. 54. Scaling by lagged range is a design assumption to keep the stop comparable across volatility regimes.

## Signal and execution

1. Count close minutes from 17:00 Chicago. Freeze the Asia high and low through 08:00 London (`m=540`, or 600 when US and UK clocks differ). Look for a break on subsequent closes through 07:20 Chicago (`m=860`).
2. Freeze a second channel through 07:35 Chicago (`m=875`). This includes Asia, London and the initial US data reaction. Look for a COMEX break on minutes 876–1110 inclusive. Require paired highs and lows for at least half the minutes in each prefix. Merge the prior session's extremes when specified below.
3. Signal on the first close at least one tick beyond either frozen boundary. Test the signed price difference in ticks. Ignore mere touches and wicks. The engine fills at the next available open. Each window contributes at most one decision and the engine skips overlapping positions.
4. Take the median high-low range of the previous 20 screened sessions, all positive and finite. Multiply by the stop percentage, round half up in ticks and floor at 20. Set `target_ticks=0` and `exit_m=min(1325, session_end)`, always after the decision. This permits a trend to run until 15:05 Chicago or an early close. The evaluation retains its own $875 daily target cap. Funded accounts have `fDayCap=0` and no payout-count cap.
5. The MFFU bridge vetoes funded submissions from six minutes before a listed Tier-1 release through five minutes after it, checks delayed fills and flattens five minutes before. The evaluation uses the common schedule. The bridge screens session open, end, safety-flat and relevant news exit bars before indicator construction. `required_minutes=()` adds no fixed bar requirement because each channel uses observed extrema over an interval.

| Ordered control | Levels | Direction expected as it increases |
|---|---|---|
| `channel_sessions` | 0, 1 | A wider or unchanged channel delays or removes signals. Expect stronger continuation among survivors. |
| `stop_pct` | 20, 30 | A wider or unchanged stop should reduce stop-outs and often reduce contract count. |

The four cells are `day_stop20`, `day_stop30`, `prior_stop20`, `prior_stop30`. Times, scale length, coverage, news, account settings and cost models are fixed. Uniform price shifts cancel in all comparisons. A roll adjustment that differs across days can affect the prior-session channel.

## Economics and falsification

Require **$750 per fleet-year** above zero ($250 per account for new code), annual ruin probability at most **5%** and mean outlay in the worst 5% of years at most **$4,000**. This leaves $1,000 of the $5,000 initial wallet on average in that tail. The MFFU model includes the provisional $165 evaluation fee, two-session settlement delay, $50 monthly VPS cost and 39% tax assumption. The first funded request requires $2,100 buffer, $1,500 reserve and $500 minimum request. Sizing risks about $150 initially, so reaching $4,100 can take many sessions.

- Bootstrap each era with 2,000 shared draws, seed 20261222, circular blocks of 21 and 63 sessions, horizon and stride 252. The largest index matrix is at most 2,000 × 2 × 252 × 8 = 8,064,000 bytes. At `s=1` the minimum B is 1,000.
- The same arm must clear the dollar threshold, simultaneous lower bound above zero and unrounded Romano–Wolf adjusted p ≤ 0.05 in both eras at both block lengths. Apply the bridge's 21-session risk and adjacent-cell checks. A losing direct neighbour disqualifies a winner.
- MGC costs are $2.58 per round trip per contract in base, $4.50 under fee stress. Separate tests apply two and four ticks per side and a causal, absolute half-edge shift. All mandatory stresses must remain profitable in each era. Check target-first sensitivity because the evaluation can impose a target. Preserve any verdict downgrade.
- Report the bridge verdict unchanged. A `KEEP` or `INSUFFICIENT_EVIDENCE` ends this grid without retuning. If every arm loses in both base eras, reject the economic premise for this wrapper.

## Synthetic power at s = 1

For each drift, generate 24 independent histories of whole-tick minute bars with the COMEX calendar, quieter Asian trading, heavier US trading and log-volatility persistence of 0.97. Typical daily volatility is 200 ticks before 2025 and 450 thereafter. On 15% of days the 07:30 open adds a zero-mean gap with standard deviation 0.35 daily sigmas. These are assumptions. The model omits roll discontinuities, bid-ask bounce, missing bars and endogenous reversals.

Each session draws a fresh random sign. Expected drift equals that sign times the stated fraction of daily volatility, distributed by minute variance weights. Use 0.30 as a modest scenario. Ignoring gaps and shortening, two intervals with equal variance weights then have squared correlation `(0.30² / (2 + 0.30²))² ≈ 0.19%`. [Baltussen et al., Table 2, panel C](https://academicweb.nd.edu/~zda/intramom.pdf#page=7) report 0.15% in-sample explanatory power for a different pooled commodity predictor of the last half hour. This is an order-of-magnitude reference. The higher drifts are deliberately strong sensitivity cases.

| Drift | First seed | Gross R per trade across arms | Annual cash for day_stop20, early / late | Economic | Significant | Statistical CHANGE |
|---:|---:|---:|---:|---:|---:|---:|
| 0.00 | 1000 | −0.013 to +0.009 | −$3,784 / −$2,375 | 0/24 | 0/24 | 0/24 |
| 0.30 | 1100 | +0.038 to +0.064 | −$2,402 / −$1,116 | 0/24 | 0/24 | 0/24 |
| 0.60 | 1300 | +0.217 to +0.293 | +$10,661 / +$5,921 | 15/24 | 0/24 | 0/24 |
| 0.90 | 1400 | +0.437 to +0.597 | +$47,790 / +$37,327 | 24/24 | 8/24 | 2/24 |

R divides each non-overlapping, scored one-micro gross outcome by its initial stop distance. Cash is mean fleet cash at block length 21 for a fixed reference arm. Columns count histories where at least one arm clears successive checks. Economic requires the 21-session cash, risk and neighbour checks. Significant adds both-era, both-block cash, lower-bound and adjusted-p checks. Statistical CHANGE applies the full bridge verdict including stresses and target-first sensitivity before evidence restrictions. The simulation stops when no arm can pass.

For speed, the power exercise uses **99 bootstrap draws** per history (p-value resolution 0.01), with the four arms paired. These rates are approximate and may differ in either direction from the registered 2,000 draws. Zero successes in 24 would still permit a pass probability of 11.7% at the exact one-sided 95% upper bound. A separate 2,000-draw check of seed 1100 at 0.30 drift failed the economic screen in all four arms. No simulated result authorizes action.

Reproduce a row from `research-harness/` with `PYTHONPATH=src:. python3 -B packs/phase3_r1_slot09_mgc_donchian_trend_mffu/synthetic.py 0.30 1100 24 99`. Substitute drift, first seed, history count and draw count. Use `0.30 1100 1 2000` for the single-history check.

## Diversification, coverage and prior exposure

For each arm, align non-overlapping one-micro MGC and incumbent MNQ trades on the **intersection of scored trading dates**. Report counts, overlap as a share of candidate trading days, Jaccard, daily net correlation and mean MGC net on MNQ losing days. Idle days contribute zero to cash statistics and remain distinct from trades that scratch. Expect low correlation (roughly ±0.1) and no systematic dependence on MNQ losses. These diagnostics never enter signals, selection or a combined portfolio.

- **PROVISIONAL_SINGLE_FEED** applies to MGC. No independent price confirmation is available. Execution physics lack measured MGC fills. Do not import MNQ slippage. Offline and platform parity remain unverified.
- **PROVISIONAL_INCOMPLETE_NEWS** applies to MFFU. The pinned calendar covers only nine FOMC statement or minutes dates in this development window, all in 2026. Earlier releases, CPI and payroll coverage are missing. Decision times avoid both usual windows, but open positions and delayed fills can cross unlisted events. The direction of any bias is unknown.
- Either restriction blocks an actionable `CHANGE`. No deployment, parity approval or holdout look follows from this study.
- The read-only registries showed no reservation for this family at design time. Earlier MNQ lunch-range and noise-band studies and the Phase 3 MES cash-open study use different signals. The proposed gold mechanism has independent regional channels, no incumbent events and no inherited policy search.
- The pre-existing draft disclosed general awareness of gold's rise, Singha's overlapping 2015–25 gold study (`2025_Forecast-to-Fill-Benchmark-Neutral-Alpha-and-Billion-Dollar-Capacity-i__308366`) and synthetic exploration of 0–2 prior sessions and 20–60% stops. No real MGC or MNQ bars were accessed for this design. Only the specified development slices are admissible. All source archives and post-cutoff feeds, including raw MGC, MNQ and the MNQ holdout, stay sealed from 2026-08-01 UTC. Phase 3 allows zero holdout looks.

## Synthetic verification

From `research-harness/`, run `HARNESS_STATE="$HARNESS_STATE" PYTHONPATH=src:. python3 -B -m unittest -v packs.phase3_r1_slot09_mgc_donchian_trend_mffu.test_synthetic`. The 31 checks include all-arm perturbation and truncation, two peeking controls, a 12,347-tick shift, 12 worked execution cases, date alignment after unequal feed exclusions, and a temporary reservation with digest and failure-path checks. The synthetic ledger and report are temporary. No host study number is spent.

## Stage 2 admission

After host review and commit, run from `research-harness/`. The launcher verifies code and admits the real-bar sweep. Only the nested `params` object goes to `--params-json`.

```bash
PACK=phase3_r1_slot09_mgc_donchian_trend_mffu
DESIGN=$(PYTHONPATH=src:. python3 -B "packs/$PACK/run_study.py" --print-reservation |
  python3 -B -c 'import json, sys; print(json.dumps(json.load(sys.stdin)["params"]))') &&
PYTHONPATH="$PWD/src:$PWD" scripts/run_phase1_worker.sh --phase phase3 --slot 9 --pack "$PACK" \
  --study-script run_study.py --mechanism mgc_asia_london_comex_session_channel_breakout_v1 \
  --hypothesis-family mgc_donchian_mffu_trend --delta-min 750 --max-ruin 0.05 --max-outlay 4000 \
  --params-json "$DESIGN"
```
