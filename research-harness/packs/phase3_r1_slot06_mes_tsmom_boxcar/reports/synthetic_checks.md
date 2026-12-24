# Slot 6 synthetic checks

**27 of 27 tests passed.** These checks used generated bars, temporary ledgers and an isolated test registry. The host registry was read only. No real-bar trial or holdout look was made.

## Reproduction

From `research-harness/` with `HARNESS_STATE` set to the worker state directory, run

```bash
export PYTHONPATH=src:.
pack=phase3_r1_slot06_mes_tsmom_boxcar
python3 -B -m unittest -v "packs.${pack}.test_synthetic"
python3 -B "packs/${pack}/run_study.py" --print-reservation
python3 -B -m "packs.${pack}.synthetic_power" --effects 1 0 3 --worlds 32 --B 1000
```

The digest of the reservation envelope's `params` is `1d848372c777b962d1b5bc68160fa22acbb360a522100ac83e09c911c52e9cfc`. The longest era spans at most five 252-session cohorts. Each bootstrap index matrix needs at most 1,000 × 5 × 252 × 8 = 10,080,000 bytes.

The host binds the following slices when reserving the design.

| Role | Development slice |
|---|---|
| Primary | `phase3/mes_nt_backadj_dev_2019_20260731.parquet` |
| Partial confirmation | `phase3/mes_unadj_dev_2025_20260731.parquet` |
| Diagnostic only | `mnq_unadj_dev_2019_20260731.parquet` |

## Harness verification

- Every arm on both synthetic MES grids passed six future-perturbation probes and six future-truncation probes. Deliberate look-ahead failed. Decisions survived a 12,347-tick shift, a negative shift and fractional shifts at an entry and rounding boundary.
- Checks covered entry timing, timed exits, stop touches, gaps, ordering within a bar, fees, slippage, half-days, simulated rolls and missing bars. Only engine tests inject positive targets. The four arms always emit zero target.
- The unit suite exercised `run_prop_study` with B=20, including a missing MNQ date. A separate full-calendar check used B=1,000, MES seed 1000 at 1×, and independent synthetic MNQ seed 1001 at 0× (level 17,000, daily SD 230 points). The synthetic secondary started on 2025-05-20 with 50-point steps on 2025-06-16, 2025-09-15, 2025-12-15, 2026-03-16 and 2026-06-15.
- The full check produced four trials and 90 report rows. All eight primary block-21 base cash means matched the power calculation exactly. Each arm had 1,702 dates in common with MNQ. Synthetic MES confirmation had zero early-era dates and 282 later dates (2025-07-01 through 2026-07-31 after warmup). The report carried `SYNTHETIC`, `PROVISIONAL_PARTIAL_CONFIRMATION` and `actionable_change=false`. These synthetic dates verify alignment and cannot establish actual diversification.

## Power assumptions and results

Each world has 1,873 calendar sessions. The two scored eras contain 1,034 and 668. A persistent volatility state with AR coefficient 0.97 and independent daily and half-hour shocks scale the minute innovations. Brownian bridge extremes approximate stop touches. The final-window SD assumption is about 0.30 of daily SD, informed by the 6.21 / 20.57 annualized volatility ratio in the local [Gao et al. paper](https://www.sciencedirect.com/science/article/pii/S0304405X18301351), Table 6.

[Baltussen et al.](https://academicweb.nd.edu/~zda/intramom.pdf#page=13) report 2,930 negative and 3,158 positive net gamma days. The model redraws the latent state with 10% probability per day, independently of volatility. Multiplying their return slopes by point moves is a modeling approximation. Drift accrues evenly over the last 30 minutes. The shorter synthetic secondary copies the same market, so this model understates feed disagreement. The synthetic diagnostic series has no role in the cash hurdle.

The table shows means across the 32 histories at 1×. Trades are annualized one-micro signal fills. Cash is after-tax bank-settled dollars for all five slots against zero under base pricing with block length 21. A gross trading edge can still leave the fleet unable to recover evaluation and operating costs from settled payouts.

| Move | Stop | Trades/year | Gross ticks/trade | 2020–2023 cash/year | 2024–Jul 2026 cash/year |
|---:|---:|---:|---:|---:|---:|
| 15 | 0.50 | 171 | 5.73 | −$798 | −$810 |
| 15 | 0.80 | 171 | 6.54 | −$883 | −$886 |
| 25 | 0.50 | 131 | 6.63 | −$897 | −$890 |
| 25 | 0.80 | 131 | 7.50 | −$930 | −$927 |

Each scenario uses the same 32 seeds. The slope is the average fitted coefficient of the last half-hour move on the preceding move. The initial hurdle requires at least one arm to earn $1,250 per year in both eras at base block 21. Only these histories can pass the full rule, which includes adjustment across all four arms at α₁ = 0.05.

| Planted slopes | Fitted slope | Final 30 min SD, points | Initial hurdle | Statistical `CHANGE` |
|---|---:|---:|---:|---:|
| 0× (null) | −0.0004 | 17.20 | 0/32 | 0/32 |
| 1× (paper calibration) | 0.0355 | 17.40 | 0/32 | 0/32 |
| 3× (amplified) | 0.1076 | 18.86 | 22/32 | 0/32 |

The simulator produced the expected 1× slope of about 0.036. Even the amplified effect failed to clear all gates. With zero successes in 32 independent histories, the exact one-sided 95% upper limit for the modeled probability is 1 − 0.05^(1/32) ≈ 8.9% per scenario. The three rows share seeds and must be interpreted separately.

## Execution evidence

| Gate | Status | Evidence still needed |
|---|---|---|
| A · Offline parity | BLOCKED | Production implementation and paired trade export |
| B · Platform parity | BLOCKED | Platform fills and matching bar export |
| C · Bars and clocks | BLOCKED | Real-feed validation after independent screening and warmup |
| D · Costs | UNCALIBRATED | The read-only execution summary has zero booked trades. No measured MNQ slippage is transferred to MES. |

