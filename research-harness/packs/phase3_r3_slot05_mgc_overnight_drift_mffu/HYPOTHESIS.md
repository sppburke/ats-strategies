# MGC overnight demand after a weak Asian start

**Phase 3 · standalone · MyFundedFutures Rapid EOD $50K · design before any real-bar run**

The family is `mgc_overnight_drift_mffu` and the mechanism is
`mgc_early_asia_discount_asia_london_demand_v1`. The read-only Phase 3 registry contained
no reservation for this family at design time. The intended first look is **s = 1, α₁ = 0.05**
with zero inherited trials. The host assigns the actual study number. No real study was reserved here.

## Why there could be a premium

An urgent seller after the COMEX close may accept a discount while fewer dealers are willing
to carry inventory. A bullion dealer or importer beginning work in Asia, followed by European
desks replenishing inventory before the morning auction, may absorb that supply. The long
takes inventory risk at two fixed times. The prediction is a positive drift after an unusually
weak start, strongest when the discount is large. Persistent information-driven selling or
immediate arbitrage could erase it. The price move is a proxy. We observe neither physical
orders nor dealer inventories.

The first research step used `python3 -B research-harness/scripts/query_papers_ro.py query`
against the local academic archive for Shanghai gold, overnight demand, the London AM fix,
overnight futures drift and precious-metals price discovery. The useful hits were

- [Boyarchenko, Larsen and Whelan](https://www.newyorkfed.org/research/staff_reports/sr917),
  local `403276`, pp. 1–4 and 48–49. Prior imbalances and European opening returns in
  US equity futures motivate the inventory hypothesis. A [later update](https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/)
  cautions that this premium can fade.
- [Lou, Polk and Skouras](https://www.sciencedirect.com/science/article/pii/S0304405X19300650),
  `caa710`, pp. 1–2. Different investor groups can generate different overnight and
  intraday stock returns. Both equity results are analogies.
- [Hauptfleisch, Putniņš and Lucey](https://onlinelibrary.wiley.com/doi/abs/10.1002/fut.21775),
  `c7ca06`, pp. 1–5 and 15. Both venues contribute to gold price discovery. New York futures
  lead on average. The [Shanghai material](https://en.sge.com.cn/h5_trading_ProductsIntroduce)
  and the archive's Shanghai/London discussion (`03bcb2`, pp. 88–89) supply market context.

The [historical COMEX overnight study](https://doi.org/10.1080/13504851.2014.922661) supports
testing the sign over a different window and sample. No paper establishes this MGC entry
rule or its net profitability. The [Shanghai day session](https://en.sge.com.cn/h5_trading_ProductsIntroduce)
starts at 09:00 local time and the [London AM auction](https://www.lbma.org.uk/prices-and-data/lbma-gold-price/lbma-gold-price)
is at 10:30 London time. Fixed Chicago windows approximate shifts in participation. Seasonal
clock differences, local holidays and the timing of orders can weaken the correspondence.
The London trade ends before the AM auction.

## Frozen signal and execution

Use the `cme_comex_metals` calendar, one-minute MGC closes, 17:00 CT origin and trading-date
labels. Screen session endpoints, the bridge ceiling, scheduled news exits and required minutes
`(270, 570, 630)` before building indicators. Skip a stale prior close after a dropped session.

1. At 20:00 CT compute **D** in ticks from the preceding trading session's calendar close to
   the current minute 180 close. The gap and first three hours both contribute. Compute the
   early high minus low over minutes 1–180 in ticks. Round differences to whole ticks.
2. From the last 20 valid earlier observations of each series compute **μ** = mean D,
   **A** = mean |D| and **R** = mean early range. Warm up 21 sessions. Require valid
   history, positive A and R, and a valid early observation. Admit when **D ≤ μ − kA**.
   `below_average` has k = 0 and `deep_discount` has k = 0.5. This one ordered parameter
   strictly narrows eligibility as k rises. Expect fewer trades and greater gross drift per
   trade at the higher threshold, with less frequent opportunities to reach payout.
3. Freeze the decision and stop for both windows. Buy at the first available open after
   each decision, conditional on the decision bar's open and close. Skip a missing London
   decision independently. Use **clip(round(0.80 R), 65, 85)** ticks from each actual fill.
   Target zero leaves funded winners uncapped. The evaluation still applies its own target.
   A gap through a stop can cost more than the stop width.

| Window | Decision CT | Next open bar | Scheduled exit CT |
|---|---|---|---|
| Asia | 20:00 (180) | 181 | 21:30 (270) |
| London | 02:00 (540) | 541 | 03:30 (630) |

Minute 570 guarantees a London open by the last allowed entry even on sparse grids. Maximum
exposure is two non-overlapping 90-minute trades. Both finish before 07:20 CT, well before
the 07:30 and 13:00 US releases and MNQ's 08:30–15:00 window. Only differences enter
indicators. Tests include a +12,347 tick shift, negative shifts and truncated futures.

## Decision contract

Use `prop_bridge.run_prop_study` with MFFU v3 preset 21, three slots, a provisional $165
evaluation fee, 30 micros maximum, funded day cap zero, $5,000 opening wallet, two-session
settlement, $50 monthly VPS and 39% tax escrow. The balance basis is provisional.
Compare annual bank-settled after-tax owner cash to **no trade**. Require at least **$750**
per year ($250 per slot for new code), ruin probability **≤ 5%** and worst-5% outlay
**≤ $4,000**. This limits the average outlay in the worst 5% of paths. Individual
paths can spend more.

MGC has tick size 0.10 and point value $10, hence $1 per tick per micro. Apply the cost
worlds separately. Base costs $2.58 round trip. Fee stress costs $4.50 all-in. With two
and four ticks of adverse slippage per side the base fee gives $6.58 and $10.58,
respectively. Double slippage takes **12.45–16.28%** of a scheduled stop, below 22%.
For `half_edge`, the bridge applies the nonnegative half of the prior mean gross ticks
per filled trade in the same sleeve, rounded to a whole tick. It moves the entry and
bracket together. We use absolute shifts and leave this stress unchanged.

Use `GOLD_ERAS` with `era_2023_2024` (2023-05-14 through 2024-12-31) and
`era_2025_2026` (2025-01-01 through 2026-07-31), B = 2,000, seed 20261222,
252-session horizon and stride, and 21/63-session circular blocks. One arm must pass
the gain, adjusted lower bound and unrounded adjusted p ≤ 0.05 tests in all four base
cells. Require the bridge's risk and adjacent-arm checks, positive cash under every
mandatory stress in both eras at block 21, and an unchanged decision under
`target_first`. **Falsifier** — abandon the proposed allocation on `KEEP` or
`INSUFFICIENT_EVIDENCE`. Do not search a new grid on these outcomes.

The date-aligned MNQ incumbent is diagnostic only. On common scored trading dates,
aggregate non-overlapping one-micro trades net of each instrument's own fee. Keep
no-trade dates at zero for correlation and separate from traded scratches for counts.
Report common dates, candidate, MNQ and overlap counts, overlap rate, Jaccard, daily
net correlation, MNQ loss days and mean MGC net on those days. Zero clock overlap
still permits shared trading dates and common macro risk. No portfolio cash is scored.

## Synthetic power appendix

The synthetic work preceded any access to development prices. Exploratory histories
informed the timing and stop choice. An earlier draft referenced 07:20 on the previous
day and held through much of the night. The final rule uses the actual previous close.
A 30-minute pilot with a 22-tick pulse and 15-minute decay produced 0/4 changes at
B = 2,000 despite positive base results. Separate low-B pilots compared 30, 60, 90 and
120 minutes and different stop scales. The 90-minute horizon gives demand time to
arrive while limiting exposure to unrelated shocks. None of the pilot seeds enters the
following estimates.

Each history has 831 synthetic COMEX dates, 402 and 408 scored sessions by era.
The generator uses a fat-tailed minute process (five degrees of freedom, four Gaussian
substeps sharing the minute scale), a fixed intraday variance curve, log volatility
with persistence 0.95 and stationary SD 0.30, and wider weekend gaps. Noise volatility
anchors span 160–800 ticks per day. The complete synthetic bars assume no data outages
or queue delays. The 830-date MNQ random walk omits 2025-01-09 to exercise alignment.

For early displacement standardized by its conditional SD, z, planted selling pressure
is **S = clip(−0.8z + 0.6ε, −1.5, 1.5)** with independent standard normal ε. Both
handoffs receive a pulse **d × √(daily noise SD / 200) × (0.25 + S)** ticks. Each
starts after a separate random 0–5 minute delay and decays exponentially with time
constant τ, normalized over 180 minutes. The pulse can turn negative after rallies.
The generator never uses eligibility, fills, exits, future noise or a study verdict.

**Scale and limitations.** At 200 ticks of daily noise, d = 30 adds 15 ticks
unconditionally across both pulses, or $1.50 per ounce. At an illustrative $2,500
this is 6 basis points. [Baur, p. 8](https://www.gata.org/files/GoldManipulationStudy-DirkGBaur.pdf#page=8)
reports roughly 5.35 basis points across a much longer PM-to-AM fixing interval and
finds no exploitable fixing strategy. This comparison only grounds the order of magnitude.
The conditional effect is deliberately strong. With approximately Gaussian z below
zero and τ = 30, the expected pre-stop move from the pulse is about 23.6 ticks in
each window, against noise SDs of 46.9 and 51.0 ticks. Two opportunities with shared
pressure, concentrated at known times, are favorable assumptions. The weaker and slower
alternatives test how much the design depends on them.

### Power at s = 1 and B = 2,000

The unit of replication is a complete price history. The two concentrated alternatives
use seeds 10000–10031. The controls use 10000–10007. Seeds are shared across scenarios
for paired comparisons. Never pool the scenarios. Intervals are 95% Wilson intervals
for the fraction of histories returning statistical `CHANGE`. They describe simulation
uncertainty conditional on the model. The 2,000 resamples within each history measure
cash uncertainty and do not increase the number of independent histories.

Counts in the verdict column are `CHANGE` / `KEEP` / `INSUFFICIENT_EVIDENCE`. Stress
counts require positive cash in both eras for the lead. The final column counts
changes where the sum of actual rounded shifts was also below 20% of the sum of
scheduled stops. It is a supplemental diagnostic.

| d | τ (min) | Histories | Verdicts | Power (95% interval) | Half edge | Double slip | Changes below 20% |
|---:|---:|---:|---|---|---:|---:|---:|
| 0 | 30 | 8 | 0 / 8 / 0 | 0.0% (0.0%–32.4%) | 0 | 0 | 0 |
| 15 | 30 | 8 | 0 / 8 / 0 | 0.0% (0.0%–32.4%) | 0 | 0 | 0 |
| 30 | 90 | 8 | 0 / 8 / 0 | 0.0% (0.0%–32.4%) | 0 | 0 | 0 |
| 30 | 30 | 32 | 16 / 10 / 6 | 50.0% (33.6%–66.4%) | 22 | 29 | 15 |
| 34 | 30 | 32 | 25 / 5 / 2 | 78.1% (61.2%–89.0%) | 27 | 31 | 22 |

**Per-trade diagnostics.** Pool executed one-micro trades from each history's lead.
Win rate is after the $2.58 fee. Gross and stop are means in ticks. Shift/stop uses
the ratio of totals. The last column measures individual entries at or above 20%.

| d | τ (min) | Trades | Win rate | Gross | Stop | Shift/stop | Entries ≥20% |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 30 | 4,712 | 44.4% | 1.64 | 78.15 | 1.55% | 0.3% |
| 15 | 30 | 6,170 | 52.7% | 15.68 | 78.28 | 8.09% | 0.8% |
| 30 | 90 | 6,168 | 55.9% | 21.63 | 78.19 | 11.66% | 2.1% |
| 30 | 30 | 25,028 | 59.1% | 29.12 | 77.68 | 15.40% | 14.3% |
| 34 | 30 | 25,532 | 60.6% | 32.86 | 77.71 | 17.34% | 28.0% |

**Median simulated annual cash in dollars** for block 21, earlier / later era.
Each input is a lead arm's bootstrap mean rounded to the nearest dollar.

| d | τ (min) | Base | Half edge | Double slip |
|---:|---:|---:|---:|---:|
| 0 | 30 | -1,723.5 / -2,262.0 | -1,852.0 / -2,288.5 | -2,686.5 / -3,192.5 |
| 15 | 30 | 283.5 / 962.0 | -1,309.5 / -1,480.5 | -1,534.0 / -1,727.0 |
| 30 | 90 | 7,399.0 / 6,171.0 | -910.5 / -714.5 | -594.0 / 130.5 |
| 30 | 30 | 17,119.0 / 18,602.0 | 436.5 / 3,132.5 | 3,329.5 / 7,958.5 |
| 34 | 30 | 23,765.0 / 27,084.5 | 1,960.0 / 5,854.0 | 8,441.5 / 14,152.5 |

**Interpretation.** At d = 30, τ = 30 the estimated power is **16/32 = 50%**.
The Wilson lower endpoint exceeds 30%. All 16 changes passed both mandatory
slippage levels, fee stress, half edge, the risk caps and both block lengths in
both eras. The lead was `below_average` on 29 of 32 histories. Half edge was the
tighter execution test, with ten failures compared with three at double slippage.
Reducing the amplitude by half or spreading the same pulse over a slower clock
gave zero changes in eight histories each. The small controls have wide intervals.
These results demonstrate sensitivity to a concentrated conditional effect. Its
existence and strength on MGC remain unverified.

**The 20% target holds in aggregate for the main plant, with exceptions on individual
entries.** Half the pooled gross mean divided by the mean stop is 18.7% at d = 30
and 21.1% at d = 34. The actual prior-only, sleeve-specific shift ratios are
15.40% and 17.34%. Using the additional history-level ratio screen leaves
15/32 (46.9%) and 22/32 (68.8%) changes respectively. A strict per-fill ceiling
is not met. Early profitable trades can raise the next shift sharply and the
85-tick maximum cannot absorb every possible mean with uncapped winners.
The experiment neither clips the prescribed stress nor removes such trades.

The power script invokes the harness scorer and counts its selected arm's statistical
verdict once per history. It tabulates generic evaluation exits by target for speed,
uses the harness's funded-day logic and runs the same bootstrap, adjustment, stress
and ambiguity checks. Unit tests compare simulator results byte for byte. An independent
unmodified `run_prop_study` replay at seed 10001, d = 30, τ = 30 and B = 2,000 matched
all 42 rows. It returned `CHANGE` on `below_average` with maximum base adjusted p
0.03848. Both arms aligned 809 dates with MNQ. The lead traded 405 common dates,
371 also traded by MNQ. Correlation was −0.043 and mean MGC net on 416 MNQ losing
dates was +$24.86. These numbers check the synthetic pipeline only.

### Reproduction from research-harness

```bash
export PYTHONPATH=src:.
pack=packs.phase3_r3_slot05_mgc_overnight_drift_mffu
python3 -B -m "$pack.run_study" --print-reservation
python3 -B -m unittest -v "$pack.test_synthetic"
python3 -B -m "$pack.test_synthetic" --drift 30 --seeds 10001 10002 --verify
for d in 30 34; do
    python3 -B -m "$pack.test_synthetic" --drift "$d" --seeds 10000 10032 --summary
done
for d in 0 15; do
    python3 -B -m "$pack.test_synthetic" --drift "$d" --seeds 10000 10008 --summary
done
python3 -B -m "$pack.test_synthetic" --drift 30 --decay 90 --seeds 10000 10008 --summary
```

The canonical design digest is `05342a8f8d60039ca6d3cb2b5672d52043b5d834e5efd659343e10d8e62d8403`.
Use the normal runner only in the host's reserved Phase 3 sweep. It binds the host
study number and code version to `ledger/trials.jsonl` and `reports/study_report.md`.

## Prior exposure and evidence limits

The brief and harness summaries disclosed earlier MGC COMEX opening, Donchian and
VWAP fade failures on 2023–July 2026 development data, low MNQ correlations and
earlier synthetic friction studies. Prior cross-instrument work also saw the 18-future
archive through 2026-12-08. This family tests a separate time-of-day inventory effect.
No new real bars were inspected here. The authorized future inputs are
`phase3/mgc_nt_backadj_dev_2023_20260731.parquet` and diagnostic
`mnq_unadj_dev_2019_20260731.parquet`, verified by the host. The holdout starts
**2026-08-01 00:00 UTC**. Zero looks. Raw `MGC_1min.csv`, `MNQ_1min.csv`,
`MNQ_m1.parquet`, later exchange bars, session-volume files and all other
post-cutoff sources remain excluded.

**PROVISIONAL_SINGLE_FEED** and **PROVISIONAL_INCOMPLETE_NEWS** both veto action.
Historical CPI and payroll coverage is incomplete even with early exits. Execution
Gate A is blocked without a production port, B without linked platform fills, and C
without independent MGC confirmation. Gate D is uncalibrated without verified MGC
fills. The synthetic calendar and execution tests do not clear those gates. No
holdout, parity clearance or live deployment follows from synthetic power.
