# FastEval50K v35

[Source](FastEval50K.cs) · [R126](R126_thirty-first_review.md) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](v35_harness.zip)

The first FastEval50K build implements all 17 C# blocks in R126 §§2.1–2.9 A and B and §3.3 HIGH. Each block fit as written. The only formatting changes are indentation, line breaks at existing continuations and blank lines. Block numbers follow the review in reading order. The six-line header summarizes the rename and corrections.

| File | SHA-256 |
| --- | --- |
| [v34 input](FastPass50K.cs) and [untouched copy](FastPass50K_v34_original.cs) | `33d54864bf4c4c67fd10e4a336b1e73a9e149676085e94aaa94935f65ba29df2` |
| [v35](FastEval50K.cs) | `46a905f235ab86adf3e6b88b29d2f78e0ae4ab62e76059a299a88f93ff8f3d7a` |

## Changes by review item

| R126 item and block | Quoted reviewer code and location in v35 | Application |
| --- | --- | --- |
| §2.1 · 1 | [3151–3158](FastEval50K.cs#L3151) `private bool IdleCashMatches(double value)` | Inserted before ReadCash. Under cashLock compare valid cash with startBalance plus confirmedProfit and, when present, eventCash within 0.005. |
| §2.1 · 2 | [4541–4547](FastEval50K.cs#L4541) `if (!IdleCashMatches(value))` | Inserted the guarded idle audit before the existing cash timeout. Calls the existing Hold path. |
| §2.1 · 3 | [1337](FastEval50K.cs#L1337) `if ((type == 4 && !IdleCashMatches(preCash)) \|\| changed \|\|` | Replaced the opening of the condition. Kept the remaining checks. |
| §2.2 · 4 | [1478–1485](FastEval50K.cs#L1478) `DrillAllowed();` then `finalBalance = ReadCash();` through `EntryWindow(type, date, true);` | Replaced v34 lines 1466–1469. Refresh cash, exposure, closing evidence and time after Simulation authorization. Kept both surrounding checks. |
| §2.3 · 5 | [2296](FastEval50K.cs#L2296) `(!Connected() \|\| DrillCashVeto() \|\| !ExposureAgrees(true) \|\|` | Check drill connectivity before the last evidence and managed handle checks. |
| §2.3 · 6 | [2337–2339](FastEval50K.cs#L2337) `if ((pType != 4 && !Connected()) \|\|` | Preserve the later connection query for ordinary entries and retain the R124 event veto. |
| §2.4 · 7 | [4463–4469](FastEval50K.cs#L4463) `!Connected() \|\|` precedes `(DrillCashVeto() \| !ExposureAgrees(true) \|` | Moved v34 line 4429 before 4426. The seventh protective quote stays before the service check. The final liquidation clock, hint, event and authorization checks remain in place. |
| §2.5 · 8 | [3716–3719](FastEval50K.cs#L3716) `(Terminal(a.State) \|\| object.ReferenceEquals(a.Order, entryOrder))` | Included earlier detached terminal objects after acknowledgment. Kept `!submittingEntry` for valid synchronous aliases. |
| §2.6 · 9 | [4080–4082](FastEval50K.cs#L4080) `match.Ids.Count != 0 && !match.Ids.Contains(item.Id)` | Inserted the drill FPX condition in refresh before DrillLegConflict. An independent row must resolve the disputed account snapshot. |
| §2.7 · 10 | [1725–1726](FastEval50K.cs#L1725) `if (contrary) c.NeedsIndependentRow = true;` | Inserted immediately after computing contrary. Kept ObserveUnbound. |
| §2.8 · 11 | [313–316](FastEval50K.cs#L313) `foreach (var old in priorTerms.Values)` and `new OrderObservation(old.Order)` | Compare detached historical orders before the priorExec loop using SameExecutionOrder. |
| §2.9 A · 12–13 | [2989–3000](FastEval50K.cs#L2989) `if (pType == 4 && !Connected())` and `!CommitReady()` | Inserted the service veto before the second CheckCommissions and replaced the later CanCommit. Kept the first CanCommit. |
| §2.9 B · 14–15 | [3005–3016](FastEval50K.cs#L3005) `if (!Connected())` and `!CommitReady()` | Repeated the move inside the existing verified historical block. The locked sequence comparison and File.Replace are unchanged. |
| §3.3 HIGH · 16 | [983–986](FastEval50K.cs#L983) `if ((item.Executed == 0 && item.TerminalAverage != 0) \|\| !Finite(item.TerminalAverage) \|\|` | Extended the terminal-average condition, keeping its continuation and failure reason. |
| §3.3 HIGH · 17 | [1003–1007](FastEval50K.cs#L1003) `fundedOrders.Exists(o => !o.Settled \|\|` and `o.Name == "FPX" && o.Executed == 0` | Replaced the expression only. Alias Filled quantity, Filled state or nonzero AverageFillPrice blocks day settlement. |
| §4 identifier and owner rename | [704–706](FastEval50K.cs#L704) and [2746–2748](FastEval50K.cs#L2746) `FastEval50K v35, module <id>, Calculate=OnBarClose` | Both calls read the executing module ID and effective Calculate as before. The second remains immediately before startup. |

The [two-request limit](FastEval50K.cs#L4405), [exhaustion notice](FastEval50K.cs#L1761), startup connection handling, all 29 public settings, durable format 9 and evaluation engine are unchanged. Scheduled starts remain ineligible for deferral. The §3.3 MEDIUM synchronous historical FPX case still fails conservatively.

## Rename

Every occurrence of `FastPass50K` in the strategy became `FastEval50K`. The namespace remains `NinjaTrader.NinjaScript.Strategies.FastPass`. Only the two identifier literals also change version. The header has the requested v35 summary. The live folder and default chain folder now resolve to `Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "FastEval50K")`. A first start with this new folder sees no prior use. There is no automatic migration or shared manual switch.

All 17 affected lines appear below, with the original and new source line numbers. The header summary on lines 2–5 also changed for v35.

```text
v34    1  // FastPass50K v34 (R124). Latch service failures after the first connection check.
v35    1  // FastEval50K v35 (R126). Renamed the evaluation strategy and its state folder.
v34   23  // FastPass50K: one strategy for a $50K evaluation account on MNQ (1-minute chart, instrument trading hours).
v35   23  // FastEval50K: one strategy for a $50K evaluation account on MNQ (1-minute chart, instrument trading hours).
v34   34  public class FastPass50K : Strategy
v35   34  public class FastEval50K : Strategy
v34  641  Name = "FastPass50K";
v35  646  Name = "FastEval50K";
v34  699  Print("FastPass50K v34, module " +
v35  704  Print("FastEval50K v35, module " +
v34  700  typeof(FastPass50K).Module.ModuleVersionId +
v35  705  typeof(FastEval50K).Module.ModuleVersionId +
v34  725  Print("FastPass50K: runs only on MNQ 1-minute bars; nothing will be traded here.");
v35  730  Print("FastEval50K: runs only on MNQ 1-minute bars; nothing will be traded here.");
v34  731  string dir = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "FastPass50K");
v35  736  string dir = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "FastEval50K");
v34  748  Print("FastPass50K: chain mode refused in realtime. No live orders or drills.");
v35  753  Print("FastEval50K: chain mode refused in realtime. No live orders or drills.");
v34  787  Print(string.Format(Inv, "FastPass50K: funded range {0}, requested {1:yyyy-MM-dd}, primary {2:yyyy-MM-dd}, secondary {3:yyyy-MM-dd}, historical data exceptions={4}",
v35  792  Print(string.Format(Inv, "FastEval50K: funded range {0}, requested {1:yyyy-MM-dd}, primary {2:yyyy-MM-dd}, secondary {3:yyyy-MM-dd}, historical data exceptions={4}",
v34 2609  string dir = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "FastPass50K");
v35 2629  string dir = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "FastEval50K");
v34 2726  Note("FastPass50K v34, module " +
v35 2746  Note("FastEval50K v35, module " +
v34 2727  typeof(FastPass50K).Module.ModuleVersionId +
v35 2747  typeof(FastEval50K).Module.ModuleVersionId +
v34 4906  Print("FastPass50K " + line);
v35 4952  Print("FastEval50K " + line);
v34 4915  Print("FastPass50K live log unavailable: " + e.Message);
v35 4961  Print("FastEval50K live log unavailable: " + e.Message);
v34 4934  string text = string.Format(CultureInfo.InvariantCulture, "FastPass50K  {0}  profit {1:F0}  floor {2:F0}  room {3:F0}  yardstick {4:F1}",
v35 4980  string text = string.Format(CultureInfo.InvariantCulture, "FastEval50K  {0}  profit {1:F0}  floor {2:F0}  room {3:F0}  yardstick {4:F1}",
v34 4949  [Display(Name = "TradeLogPath", Description = "Strategy Analyzer only: file for the list of trades (empty: Documents\\NinjaTrader 8\\FastPass50K\\chain_<time>.csv).", GroupName = "Mode", Order = 3)]
v35 4995  [Display(Name = "TradeLogPath", Description = "Strategy Analyzer only: file for the list of trades (empty: Documents\\NinjaTrader 8\\FastEval50K\\chain_<time>.csv).", GroupName = "Mode", Order = 3)]
```

## Exact string literal audit

All 719 v34 literal occurrences remain in order after the 12 substitutions below. The five inserted occurrences bring the total to 724. All five values already existed in v34. Quotation marks, internal spaces, trailing spaces and source escapes are literal.

```text
v34  641  "FastPass50K"
v35  646  "FastEval50K"
v34  699  "FastPass50K v34, module "
v35  704  "FastEval50K v35, module "
v34  725  "FastPass50K: runs only on MNQ 1-minute bars; nothing will be traded here."
v35  730  "FastEval50K: runs only on MNQ 1-minute bars; nothing will be traded here."
v34  731  "FastPass50K"
v35  736  "FastEval50K"
v34  748  "FastPass50K: chain mode refused in realtime. No live orders or drills."
v35  753  "FastEval50K: chain mode refused in realtime. No live orders or drills."
v34  787  "FastPass50K: funded range {0}, requested {1:yyyy-MM-dd}, primary {2:yyyy-MM-dd}, secondary {3:yyyy-MM-dd}, historical data exceptions={4}"
v35  792  "FastEval50K: funded range {0}, requested {1:yyyy-MM-dd}, primary {2:yyyy-MM-dd}, secondary {3:yyyy-MM-dd}, historical data exceptions={4}"
v34 2609  "FastPass50K"
v35 2629  "FastEval50K"
v34 2726  "FastPass50K v34, module "
v35 2746  "FastEval50K v35, module "
v34 4906  "FastPass50K "
v35 4952  "FastEval50K "
v34 4915  "FastPass50K live log unavailable: "
v35 4961  "FastEval50K live log unavailable: "
v34 4934  "FastPass50K  {0}  profit {1:F0}  floor {2:F0}  room {3:F0}  yardstick {4:F1}"
v35 4980  "FastEval50K  {0}  profit {1:F0}  floor {2:F0}  room {3:F0}  yardstick {4:F1}"
v34 4949  "Strategy Analyzer only: file for the list of trades (empty: Documents\\NinjaTrader 8\\FastPass50K\\chain_<time>.csv)."
v35 4995  "Strategy Analyzer only: file for the list of trades (empty: Documents\\NinjaTrader 8\\FastEval50K\\chain_<time>.csv)."
```

| v34 occurrence at insertion site | v35 line | Exact inserted literal | Use |
| --- | ---: | --- | --- |
| None | 316 | `""` | Invalid historical order key |
| None | 1004 | `"FPX"` | Funded historical order name comparison only |
| None | 2991 | `"drill changed on final fee read"` | §2.9 A existing exception reason |
| None | 3007 | `"drill changed on final fee read"` | §2.9 B existing exception reason |
| None | 4546 | `"unexplained cash difference, reconcile account history"` | §2.1 existing Hold reason |

### Evening tools

The only newly reached fault paths reuse v34 text. The idle reason already appeared at v34 line 3394. The final-fee reason already appeared at 2979 and 2992. The existing wrappers can render the following message bodies. Note adds one timestamp. The idle guard requires an unheld instance. The additional idle fault form is included for completeness if a fault intervenes.

```text
HOLD: unexplained cash difference, reconcile account history (no new entries until restart)
additional safety fault: unexplained cash difference, reconcile account history
HOLD: state write failed: drill changed on final fee read (no new entries until restart)
additional safety fault: state write failed: drill changed on final fee read
```

The DataLoaded Print and the account-log Note use the same body with the executing module ID. The offline historical replay printed the following line.

```text
FastEval50K v35, module bf17a456-b95b-41d6-b3ae-091b162c2c1e, Calculate=OnBarClose
```

The new fault sites introduce no new wording, leading connection label or second timestamp. The literal `"FPX"` in the funded predicate never goes to the logger. The unchanged [December 15 grammar](evidence_1215/log_grammar.py) accepted the v35 identifier, idle HOLD, final-fee HOLD, additional fee fault, 86 updates and seven clearances. No event candidate, trading form, malformed line or embedded timestamp was found. See `matrix126.py`, `check_notes.py` and the two `*-idle.log` receipts.

The harness checks the v34 hash and reconstructs the entire v35 body from R126 and the rename. Its standalone Roslyn C# 7.3 compilation used an offline service library with warnings as errors. The supplied installed compilation receipt covers v34. A new installed build and module check remain necessary for v35.
