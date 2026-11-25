# Fixed readings before scoring

The July deployment table labels S115 Trend & Momentum and identifies its window, bias, instrument and period (Q3Q4_ForwardTest_Full_Table.txt:1–11). It places open Strategies 3 and 6 in the same category (lines 6, 15). These readings are limited probes of that description. The archive does not assert that S115 uses any of them.

| ID | Target direction at each eligible close | Provenance |
|---|---|---|
| body | Sign of current close minus current open | Parameter-free bar momentum |
| close-step | Sign of current close minus previous close | Parameter-free bar momentum |
| session | Sign of current close minus ETH session open | Parameter-free session trend |
| momentum14 | Sign of close minus close 14 bars ago | Price displacement horizon in open Strategy3:62 and its @PFE:75–80 |
| pfe-rise | Long iff PFE(14, 10) rose, short otherwise | Open Strategy3:62,75–83, direction read verbatim |
| pfe-zero | PFE(14, 10) compared with zero | Open Strategy3:62 and its @PFE:48–52,75–81 |
| dsto6-open | Long iff DoubleStochasticsinput(PFE(14,10),10) ≥ 90 and price DoubleStochastics(10) rises, short iff ≤ 10 and price DoubleStochastics fails to rise | Open Strategy6:58–69,81–93, decision read verbatim |
| dsto6-latch | Preserve the last non-neutral dsto6-open direction across bars | State interpretation of the two-rail published Strategy6 conditions |
| dsto-pfe-mid | PFE DoubleStochastics(10) compared with its 50 midpoint | Open Strategy6:67–68 and DoubleStochasticsinput:79–94, midpoint documented as the seed |
| dsto-price-mid | Price DoubleStochastics(10) compared with its 50 midpoint | Open Strategy6:69 and @DoubleStochastics:77–94 |
| lin-cross | LinReg(14) crossing above/below VWMA(14) | Open Strategy1:59–68,80–89, direction read verbatim |
| lin-state | Sign of LinReg(14) minus VWMA(14) | Direction state of open Strategy1's published pair |
| lin-slope | Sign of price regression slope over 14 bars | Trend-only reading using open Strategy1's regression length |

Score ties in signed readings as neutral. For each of these fixed readings apply the 20-bar Analyzer requirement, 12:30 inclusive to 16:00 exclusive on the signal bar, native managed reversal and native session close. The time window implementation parallels open Strategy1_Enhanced:78–112. A recurring eligible close enters from flat or reverses on an opposite direction. Test direct entry/reversal and native close prices separately on the keyed entries. Also score the literal fill-stamp gate and a no-reversal/hold-to-session-close exit as controls.

## Follow-up verification of the leading reading

- For consecutive keyed trades, start from the previous keyed flat state after a session close, or from the previous trade's keyed live position when its exit was a reversal. Predict the next filled entry, including the simultaneous reversal entry.
- For excursion fields, compare three fixed readings for a reversal exit: held bars strictly before the reversal fill, those bars plus the exit open, and all bars through the reversal fill bar. For native session close the position is exposed to the full last bar under all three readings.
- Compare the 2025–2026 NQ run from its own start and warmup. A Strategy Analyzer start without prior bars is distinct from a calendar slice of the longer run.
- Check daily and all-history realized P&L ranges for cap activation. Default-cap data can only test nonbinding equivalence across the published May and July cap descriptions.
