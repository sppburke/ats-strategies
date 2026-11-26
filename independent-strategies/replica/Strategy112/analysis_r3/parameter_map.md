# Strategy 112 panel and March Strategy 108 crosswalk

The two allowed Strategy Analyzer readbacks contain 57 PDEX fields in common, 39 strategy properties and 18 Analyzer or bar properties. Three additional controls select the backtest type, instrument and bar type. The strategy settings are identical. Filtered readbacks

## Strategy properties

| Strategy 112 property | Default | Role and evidence |
|---|---:|---|
| CompressionLookback | 50 | Mean of high minus low. March used G1LongLookback and G1ShortLookback for separate ratios by side. April presents one magnitude. |
| CompressionThreshold | 0.40 | Coil cutoff in the prior source's range-ratio scale. Zero keyed submissions clear a hard current-bar coil requirement. Antecedent coil, soft compression and release are distinct readings. |
| ATRLookback | 14 | Length of ATR for expansion. The March 14-bar RSI has the same period by default and computes a different statistic. |
| ATRAvgLookback | 50 | Length of ATR reference average. Current versus prior reference is unspecified. |
| VolumeLookback | 20 | Volume reference window. Current and prior SMA gates admit all keyed submissions. The exact reference and contribution to magnitude remain ambiguous. |
| ROCPeriod | 20 | Lag for close-to-close ROC percentage. Maps to March G3LongRocPeriod. April names ROC as the primary direction input. |
| OBVSmaPeriod | 100 | Reference SMA for signed cumulative volume. Maps to March G4ObvSmaPeriod. |
| BarStructureLookback | 5 | Direction's price-action window. Candle votes, close-to-close votes, signed body sizes and bar location are different readings. |
| MagnitudeThreshold | 0.30 | Minimum scalar energy. The panel supplies its level. April leaves the coordinate's scale and normalization open. |
| DirectionThreshold | 0.20 | Symmetric threshold around zero per the April description. The March long ROC threshold has the same value in percentage units. |
| AdaptiveEnabled | false | Adaptive path disabled in both runs. |
| AdaptiveWindow | 20 | Candidate rolling performance window if adaptation is on. Exact behavior unobservable at the supplied settings. |
| AdaptiveMinWinRate | 0.30 | Candidate win-rate cutoff if adaptation is on. Threshold adjustment direction and mechanics unspecified. |
| EnableRotation | false | Rotation path disabled in both runs. |
| RotationWindow | 50 | Rotation lookback. The operation it controls and the axes it acts on are unspecified. |
| ErrorCorrectionMode | false | Optional error-correction path disabled in both runs. |
| ErrorBufferSize | 30 | Size of optional error history. Contents and update rule unspecified. |
| StateSmoothBars | 5 | State smoothing horizon. The post doesn't specify which inputs or coordinates it smooths, the smoother, or the ordering relative to thresholding. |
| EnableLongs | true | Enables long submissions, as in March. |
| EnableShorts | true | Enables short submissions, as in March. |
| LongStopTicks | 25 | Distance from long fill to stop. |
| ShortStopTicks | 50 | Distance from short fill to stop. |
| LongLimitOffsetTicks | 12 | Subtracted from the decision close for a long quote. March had a common LimitOffsetTicks. |
| ShortLimitOffsetTicks | 6 | Added to the decision close for a short quote. |
| LongCancelBars | 10 | Panel lifetime for a long entry order. The native managed order reading uses fresh one-bar placements. Fills alone leave most cancelled or refreshed orders unobservable. |
| ShortCancelBars | 3 | Same lifetime control for a short entry order. March had a common CancelAfterBars. |
| MaxHoldMinutes | 240 | Duration control. Three keyed trades in each run last longer, ruling out March's unconditional duration exit at this panel setting. |
| BreakevenMinutes | 0 | Disables time-based breakeven. March checked the current close against the entry price after a delay. |
| Contracts | 1 | Managed order quantity, as in March. |
| MaxDailyTrades | 100 | Daily count ceiling, with a March analog in its tracked session count. This ceiling does not bind in the exports. |
| ProfitTargetTicks | 330 | Target distance from fill. March had a target on its separate dip scalp. |
| BreakevenAtMFETicks | 0 | MFE-based breakeven path inactive. Trigger and modification details unspecified. |
| CooldownBarsAfterLoss | 10 | Last losing exit plus ten bars before another order submission. April explicitly describes suppressing closely repeated entries after a loss. |
| EnableSessionFilter | false | Optional clock-entry gate disabled. Historical exit-on-session-close is a separate Analyzer control. |
| SessionStartHour | 13 | Opening boundary of the optional clock-entry gate. |
| SessionEndHour | 17 | Closing boundary of the optional clock-entry gate. |
| EnableRegimeFilter | true | Price regime guard enabled. |
| RegimePeriod | 500 | Contrarian close versus ready-only SMA(500) admits every keyed order. March's G1LongLookback is also 500 but measures range. |
| RegimeTrendFollow | false | Chooses the contrarian sign of the regime comparison. |

## Analyzer and bar properties

| Control | Second 90 / Minute 2 | Role |
|---|---|---|
| MarketDataType | Last | Last-trade bars. |
| Value | 90 / 2 | Bar interval in the units selected by the bar-type control. |
| From | 08/13/2026 / 11/01/2025 | Requested Analyzer start date. The actual first bars are from the corresponding evening session open. |
| To | 11/13/2026 | Requested Analyzer end date. |
| TradingHoursInstance | instrument settings | Session segmentation comes from the native bars. |
| IsStableSession | true | Captured Analyzer session setting. Local replay uses the exported session boundaries. |
| IncludeCommission | false | Both exports have zero commission. |
| BacktestCommissionTemplate | None | Commission template selection. |
| MaximumBarsLookBack | TwoHundredFiftySix | Default NT strategy series storage limit. The independent uses infinite lookback for custom series. |
| BarsRequiredToTrade | 20 | NT order warm-up. The modeled readiness adds the longest coordinate lookback. |
| OrderFillResolution | Standard | Historical OHLC fill model. |
| IsFillLimitOnTouch | false | Requires penetration to fill a limit. |
| Slippage | 2 | Two ticks for applicable market and stop executions. |
| EntriesPerDirection | 1 | One managed entry per direction. |
| EntryHandling | AllEntries | NT managed entry handling. |
| IsExitOnSessionCloseStrategy | true | Native session liquidation. Both keyed runs end at their first such exit. |
| SetOrderQuantity | Strategy | Quantity comes from Contracts. |
| TimeInForce | Gtc | Native order time-in-force. |
| Backtest type control | Backtest | Single Analyzer run. Outside the PDEX count. |
| Instrument control | NQ DEC26 / NQ 12-26 | Instrument selection in the respective panel. Both trade exports label it NQ DEC26. Outside the PDEX count. |
| Bar type control | Second / Minute | Unit for Value. Outside the PDEX count. |

## March computations and what survives in April

| March open-source computation | Strategy 112 connection |
|---|---|
| Circular close, range, return and volume buffers, gated by maximum lookback and BarsRequiredToTrade | Bar history, coordinate periods and warm-up. The April post supplies no state initialization recurrence. |
| Current range divided by separate G1 range means, compared with G1Threshold | CompressionLookback and CompressionThreshold replace the side-specific G1 controls. Raw range ratio survives as a plausible primitive. |
| Return population standard deviation, percentile against its own rolling history | No direct G2 controls in 112. ATRLookback and ATRAvgLookback describe a different volatility primitive. March's rank convention gives a possible normalization, which Round 2 scored. |
| Percentage ROC for longs, short simple-gain/loss RSI, asymmetric cutoffs | ROCPeriod corresponds directly. The 112 panel has no short RSI or RSI cutoff. DirectionThreshold acts on the combined scalar. |
| Incremental OBV using sign of close change, SMA of cumulative OBV, same above-SMA vote in both four-gate tallies | OBVSmaPeriod is direct. April needs signed polarity in both directions, leaving scale and weighting open. |
| One point per enabled gate, MinGatesRequired, long wins simultaneous qualification | Two scalar thresholds and the positive energy momentum condition supersede four-gate tallying. Default one-point contributions support equal-vote readings by analogy. |
| Daily low, distance to low, separate dip scalp, pending order, bracket and duration | The April panel and both trade lists cover the Polar entries. |
| Position tracking and pending order updates, limit offset, stale cancellation, stops, time-based breakeven and duration | EnableLongs/Shorts, Long/ShortLimitOffsetTicks, Long/ShortCancelBars, Long/ShortStopTicks, MaxHoldMinutes, BreakevenMinutes and Contracts. |
| Session/date count and consecutive win/loss counters | MaxDailyTrades and an analog for CooldownBarsAfterLoss or Adaptive controls. The available April runs leave enabled mode internals unresolved. |
| Visual arrows, bar coloring, gate labels, tables and win/loss overlay | No corresponding display properties in the captured strategy panel. |
| NT managed-order and historical Analyzer defaults | The corresponding Analyzer controls above. |

[March source, signal and execution](../../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L229) · [March source, statistical engine](../../../../downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD/src/Strategies/Strategy108.cs#L435) · [April description](../../../../content/strategy-descriptions/2026-04-22-automated-trading-strategy-112-108v2/index.md#L145)
