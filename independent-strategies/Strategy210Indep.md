# Strategy210AIndep and Strategy210BIndep

> **Status (2026-11-24): exact clones, verified in NinjaTrader.** Each class matches its keyed build on every recorded run (4 in all): byte-identical `trades.csv` exports. See *Native verification* at the end. Where the text below says native compilation or replay is pending, it describes the state before those runs. Parity is established for the recorded settings only; other parameter values and real-time order handling have not been compared.

Independent NinjaTrader 8 strategies for the October 2026 ATS 210A Robust and 210B Ladder6 releases. The specification comes from the archived newsletter and the Analyzer settings visible to a licensee. Four historical trade exports were used to score fixed interpretations. The strategies use NinjaTrader's built-in `ATR(14)`. No build internals were opened and no archived indicator source is required.

The local replay matches every modeled trade in all four audit overlaps. NinjaTrader 8.1.7.2 compilation and a byte comparison of its complete Analyzer exports are pending.

## The rule

> **Round 2 changed this rule (2026-11-24).** The class implements the revision listed under *Round 2 revision* below; where this section or the test cases below differ from that list, the list and the code are current.

At each one-minute bar close on the US Central platform clock, compute two quantities over the last `Window` close-to-close changes, including the current bar.

```text
net = Close[0] - Close[Window]
activity = sum(abs(Close[j] - Close[j+1]), j = 0..Window-1) / (Window * ATR(14)[0])
```

- When flat between 09:35 and 15:55 inclusive, submit `NS_FlowLong` for positive `net` or `NS_FlowShort` for negative `net` if activity is inside `[MinFlowAtr, MaxFlowAtr]`. Zero net has no entry. Submit at most six times per platform date and stop submitting for the day when realized P&L reaches or crosses −$1,000.
- Set stop and target from **the fill price** in ticks. Round signal-bar ATR times the appropriate multiple to the nearest tick, with a minimum stop distance of one point (round 2). A uses 1× stop and 4× target. B uses 1.5× stop and 6× target.
- While holding, exit as `NS_FlowBreak` at the next open when `net` points strictly against the position. At zero net keep the position. The market exit has priority over the bracket on its fill bar. NinjaTrader manages the session-close exit.
- In the historical model, if a `NS_FlowBreak` fill bar opens on the safe side of the old stop and trades strictly through the old target, suppress an otherwise eligible entry from that bar and count the attempt toward the daily cap. Round 2 adds: a qualifying retry on the next bar is also suppressed and counted if that bar opens strictly through the same target. Two other readings that charge the extra slot immediately give the same exports; an order-event trace would separate them. The one divergent B date and alternate readings are documented in [FINDINGS.md](replica/Strategy210/FINDINGS.md).

## Documented, panel, and measured elements

| Element | Evidence | Implementation and status |
|---|---|---|
| NQ, one minute | [210 post:160–169](../content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md#L160) | **Documented.** The local and audit series are NQ 12-26, Last, CME US Index Futures ETH. |
| Close-to-close flow, directional following, no next-bar forecast | [210 post:92](../content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md#L92), [post:114–134](../content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md#L114) | **Documented** at concept level. The sign of net Window travel matches all 11,297 local long-window entry sides. |
| `Window=8`, `MinFlowAtr=0.55`, `MaxFlowAtr=1.5` | [A panel:37–43](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy210A_LIC/meta.json#L37), [B panel:37–43](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy210B_LIC/meta.json#L37) | **Panel.** Mean absolute change over Window divided by signal ATR(14) is **measured**. The inclusive band and minimum-only reading agree at the audited settings. |
| `LaminarRe=99`, `TurbulentRe=199` (A) or `198` (B) | [A panel:38–39](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy210A_LIC/meta.json#L38), [B panel:38–39](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy210B_LIC/meta.json#L38), [210 post:114–134](../content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md#L114) | **Panel.** Properties are exposed. The audited defaults admit multiple indistinguishable Reynolds readings, so the two properties are informational in this implementation. |
| Entry clock, daily realized loss and order count | [A panel:44–47](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy210A_LIC/meta.json#L44), [B panel:44–47](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy210B_LIC/meta.json#L44), boundary scores (`replica/Strategy210/analysis/replay_scores.csv`, regenerable, not committed) | **Panel and measured.** The Central 09:35 signal explains 09:36 fills. Block at realized P&L ≤ −`DailyLossLimit`. A calendar date and CME trading date give the same results in these daytime windows. |
| ATR brackets and precedence | [A panel:42–43](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy210A_LIC/meta.json#L42), [B panel:42–43](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy210B_LIC/meta.json#L42), [210 post comparison figure:126](../content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md#L126), bracket scores (`replica/Strategy210/analysis/bracket_scores.csv`, regenerable, not committed) | **Panel and measured.** ATR(14) on the signal bar, nearest tick from the execution. Standard fills, strict-through limits, market exit before bracket on a flow-exit fill bar. |
| Entry names, `NS_FlowBreak`, strict reversal, and the historical target conflict | Oracle census (`replica/Strategy210/analysis/profile.out`, regenerable, not committed), exit scores (`replica/Strategy210/analysis/flow_exit_scores.csv`, regenerable, not committed), target conflict scores (`replica/Strategy210/analysis/managed_conflict_scores.csv`, regenerable, not committed) | **Measured.** The reversal replay matches every exit with real oracle entries. The counted suppressed attempt is an inference from order competition and the daily cap. |
| B settings for adding, reversing, and weekday/hour cells | [B panel:48–50](../../ats-strategies-backtests/2026-11-17/runs/doc_Strategy210B_LIC/meta.json#L48), [210 post:126–134](../content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md#L126) | **Panel, concept documented.** Audited at one contract, false, and empty. The independent behavior for alternate values is described below. |

## Behavior notes

- The time entry gate evaluates signal-bar close timestamps. A market fill is stamped at the end of the next one-minute bar and executes at that bar's open. Flow exits and same-bar brackets can make an entry on the following minute possible.
- The strategy continues to manage open positions outside the entry window. Early session closes use the instrument template. Native historical session-close order timing is part of the box comparison.
- B can add one contract per further qualifying same-direction bar, up to `MaxPyramidContracts` and the daily submission cap, using the position's initial bracket distances for each added fill. `ReverseSignals` reverses the directional sign for entry and flow exit. A nonempty `CalendarCells` accepts comma-separated weekday and Central hour pairs such as `Monday:09,Tuesday:10`. These are independent choices for off-default behavior and have no parity claim. The historical overlap rule is scoped to a one-contract position.

## Compile and run

1. Copy [Strategy210AIndep.cs](Strategy210AIndep.cs) and [Strategy210BIndep.cs](Strategy210BIndep.cs) into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile in the NinjaScript Editor. Each class is standalone.
2. In Strategy Analyzer, use Backtest, NQ 12-26, Minute 1, Last, `<Use instrument settings>`, stable session on, and commissions off. The four exact date ranges and default parameter assignments are in [RESULT.json](../../ats-strategies-backtests/2026-11-24-replication/Strategy210/RESULT.json).
3. Both classes set OnBarClose, 40 required bars, 256 maximum indicator lookback, Standard fill resolution, false fill-on-touch, zero slippage, AllEntries, GTC, strategy quantity and session-close exits. A sets `EntriesPerDirection=1`. B sets `EntriesPerDirection=100` and its position cap defaults to one. The NinjaScript 30-second session-close setting follows the archived NT strategy template. The audit panels report the session-close enable flag.

## Independent test cases

| Test | Setup | Expected |
|---|---|---|
| Clock and eligibility | 09:35 Central, flat, positive net, Window 8, ATR 10, path 44 | Submit `NS_FlowLong` at the minimum 0.55 activity. Historical market fill is stamped 09:36. |
| Direction and low activity | Negative net with ATR 10, path 40, Window 8 | No order at activity 0.50. With path 64 the order is `NS_FlowShort`. |
| Fixed bracket | Long fills at 20,000 with ATR 10 at submission | A stop 19,990 and target 20,040. B stop 19,985 and target 20,060. |
| Flow reversal | A long has net zero, then net negative | Hold through zero. Submit `NS_FlowBreak` at the first negative close and fill at the next open if the bracket has not already closed the position. |
| Competing historical target | Short flow exit fills at the open. That bar opened on the safe side of the old stop and traded strictly through the old profit target, and another entry passes at the close. | The old exit keeps `NS_FlowBreak`. The immediate re-entry consumes a daily slot with no fill. A competing stop does not consume such a slot. If the next bar opens strictly through the same target, a qualifying retry there consumes another slot with no fill (round 2). |
| Daily guards | Five attempts with realized P&L above −$1,000, then one more attempt, or a day at exactly −$1,000 | Sixth allowed if other gates pass. Seventh or an entry at the realized loss limit is blocked. |
| Session close | Early close while still in a B trade | Flatten with the platform's `Exit on session close` rule. |

## Local verification (before the native runs)
Local NQ 1-minute data covers 2022-12-11 17:01 through 2026-11-13 15:59 Central. The first measured daytime signal is on 2022-12-12, after 300 warm-up bars. The score for each window compares exit stamp, price and label conditional on the oracle entry, then separately compares free-running entry/exit stamps, side, quantity, prices, labels and P&L.

| Oracle | Next entries exact | Exits exact | Free-running identical | Recall / precision | Local P&L, each |
|---|---:|---:|---:|---:|---:|
| A long, local overlap | 5,689/5,689 | 5,690/5,690 | 5,690/5,690 | 100% / 100% | −$27,275 |
| B long, local overlap | 5,606/5,606 | 5,607/5,607 | 5,607/5,607 | 100% / 100% | −$19,770 |
| A short, full window | 1,370/1,370 | 1,371/1,371 | 1,371/1,371 | 100% / 100% | $12,510 |
| B short, full window | 1,341/1,341 | 1,342/1,342 | 1,342/1,342 | 100% / 100% | $10,750 |

The local model leaves Analyzer export-only fields such as MAE and MFE to the native run. No local NQ data was available from January 2019 through December 11, 2022. See [FINDINGS.md](replica/Strategy210/FINDINGS.md) for the score ledger and evidence for the competing-target behavior.

## Round 2 revision (2026-11-24)

The first candidate matched both recent-window runs (2025-11 to 2026-11) byte for byte in NinjaTrader. Over 2019–2026, 210A had eight trades with a different exit (price, time or type), two extra trades and one missing one, all between February 2019 and February 2020; 210B had two trades with different stop prices, both on 2019-11-28. A second pass, working from NinjaTrader's 2019–2022 one-minute bars, changed:

- Apply a one-point minimum stop distance before converting the signal ATR bracket to ticks in both classes.
- Count a suppressed historical entry when the old target is crossed on a flow-exit bar, including bars that cross both brackets after opening on the safe side of the stop.
- Count and suppress a qualifying retry on the next bar when its open is strictly through the same target.

Evidence and every reading scored: [FINDINGS_R2.md](replica/Strategy210/FINDINGS_R2.md). The *Native verification* table below is for the revised class.

## Native verification (NinjaTrader 8.1.7.2, a7-max, 2026-11-24)

Compiled in NinjaTrader and run in the Strategy Analyzer with each keyed run's own settings (same market, bars, window and parameters; Analyzer defaults from the class's SetDefaults). **4 of 4 runs match the keyed build**: 4 with a byte-identical `trades.csv` (SHA-256 of the export).

| Class | Keyed run (oracle) | Market | Bars | Window | Trades | Net (before costs, to the dollar) | Export |
|---|---|---|---|---|--:|--:|---|
| `Strategy210AIndep` | `doc_Strategy210A_LIC` | NQ 12-26 | Minute 1 | 01/01/2019–11/13/2026 | 11,697 | −$27,390 | `807e3793ccf8…` identical |
| `Strategy210AIndep` | `key_Strategy210A_LIC_key` | NQ 12-26 | Minute 1 | 11/01/2025–11/13/2026 | 1,371 | +$12,510 | `427e0f6ff0aa…` identical |
| `Strategy210BIndep` | `doc_Strategy210B_LIC` | NQ 12-26 | Minute 1 | 01/01/2019–11/13/2026 | 11,555 | −$6,940 | `04fc8151062e…` identical |
| `Strategy210BIndep` | `key_Strategy210B_LIC_key` | NQ 12-26 | Minute 1 | 11/01/2025–11/13/2026 | 1,342 | +$10,750 | `4df4e27ec418…` identical |

The independent's exports are regenerable from the class and these settings; they are not committed.
