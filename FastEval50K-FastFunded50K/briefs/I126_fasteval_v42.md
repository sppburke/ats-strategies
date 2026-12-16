You are implementing version 42 of the NinjaTrader 8 strategy `FastEval50K.cs` (until v34 named FastPass50K) in your current
folder. Edit that file in place. It is v41; an untouched copy is `FastEval50K_v41_original.cs`, the v41 notes are `v41_CHANGES.md`,
`v41_SCENARIOS.md`, `v41_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v41 harness is `v41_harness.zip` (unpack it
into a scratch folder inside this folder and extend it). v41 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0
errors and 0 warnings (`v41_compile_receipt.txt`, `v41_compile_SHA256SUMS`). Its review `R140_thirty-eighth_review.md` approved v41
for the evaluation regressions, the flat-account tests and the first one-micro DEMO calibration (v41 is installed today for that).
Do not start other agents. Do not use the network. Write only inside this folder.

Context: every "payout", "account", "floor" and "reserve" in the funded sections is a variable or a row of the strategy's own
historical simulation on recorded market data; no real account, money or third-party system is involved. The live paths run only
on NinjaTrader's simulated DEMO account until the owner decides otherwise.

## Purpose of this round

Until now every live correction protected the one-micro drill (type 4). Before any real money, the ORDINARY live trades (types 2
and 3, several micros, up to MaxMicros) need the same protection. This round is the shared work for both bots: the funded bot
FastFunded50K is derived from this code afterwards. The owner (16 Dec): "i want both FastEval50K and FastFunded50K to be ready as
soon as possible" and "Make sure to avoid review churn": one complete round on a fixed work list, then one review.

## Work list (implement every item; line numbers in the funded review refer to `reviews_funded/FastFunded50K_v2.cs`, whose live
## code is FastEval50K v39's: map them to the equivalent v41 code)

A. `reviews_funded/RFF2_review_ff2.md` section 4 (ordinary live protection, written for the funded bot but about the shared code):
   the "Remaining limitation" of every row of the 4.1 coverage table, and 4.2 (execution collection and callback conflicts can
   authorize competing actions), 4.3 (false zero-fill retirement and ignored late fill evidence), 4.4 (ordinary protective evidence
   and final quote checks), 4.5 (cash can change after entry or commitment validation), 4.6 (a throwing commission getter discards an
   ordinary execution), 4.7 (matching cash cannot prove fresh history), each with its stated or experimental correction.
B. RFF2 section 5 items 1-5: generalize callback evidence protection (execution objects, immutable identities, cumulative counts,
   prior history, duplicate timing, retired entries, late amendments) for types 2 and 3; generalize protective-order verification
   (earlier entry and exit references, independent corroboration after disputes, protective OCO relationships, target execution
   against the correctly attributed lot); refresh dispatch authority (closing execution visibility, exposure, cash, quote, service
   and clock before cancellation and FPX submission); strengthen durable accounting (startup and rollover history, cash-event
   discrepancies, commission getter failures, late fee changes, final replacement evidence); carry the R135/R137 sections 2.1-2.6
   invariants into the ordinary paths. RFF2: "Do not simply remove every `pType == 4` condition. Several helpers explicitly assume a
   single execution or quantity one. They require generalization around execution quantities and protective lots."
C. `R140_thirty-eighth_review.md` "Later batch before real money", `R137_thirty-seventh_review.md` sections 2.7-2.9 and
   `R135_thirty-sixth_review.md` sections 2.7-2.9, where they concern ordinary trades.
D. RFF2 section 5 item 6, the multi-micro qualification in the harness: separate entry executions at distinct prices, partial
   cancellation, several protective pairs, partial FPX, concurrent callbacks, lock contention, incomplete reconnect replay and
   competing closing executions; plus each item's adverse cases with clean controls.
Out of scope: fees (RFF2 5.7: `VerifiedRoundTurn` stays -1 until tonight's calibration evidence is reviewed); the funded transformation
(later); the startup connection handling (unchanged: a scheduled start stays ineligible for the startup exemption).

## Rules

1. Small, targeted C# 7.3 changes; where a design choice is needed, choose the most conservative behaviour (HOLD rather than act,
   never a new exposure) and say why. No new public property, no new logging path or mechanism beyond what the items need; keep the
   namespace `NinjaTrader.NinjaScript.Strategies.FastEval`, the class, `Name`, the state folder and all names.
2. The drill path (type 4) keeps its behaviour: every v41 harness case and R140's calibration fixtures pass unchanged; where a
   shared helper is generalized, show the drill results identical.
3. Any new log text keeps the evening tools working: none of these words in any letter case or spacing: `startup`, `watchdog`,
   `MANUAL`, `Simulation drills`, `HOLD` (except through the existing Hold path), `FPX`, `order`, `pending`, `reconnect`,
   `execution`, `signed strategy`, no second time stamp, no text beginning with `connection`; change no existing log message.
   Quote every new text exactly in CHANGES.md.
4. The build-identifying message reads `FastEval50K v42, module <id>, Calculate=OnBarClose` in both places.
5. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must produce identical trades to v41 (the
   3,853-row comparison with baseline and extreme settings), and the funded Analyzer path with `Funded=true, FundedVersion=10` must
   still match `funded_chain_v10.csv` and `funded_payouts_v10.csv` (with the four documented historical data exceptions).

## Deliverables

- `FastEval50K.cs` (v42), compilable, v42 changes in the header comment.
- `CHANGES.md` (one row per work-list item: what changed, where, which review section, the invariant it now enforces for types 2
  and 3; an exact text audit of every string literal added or changed), `SCENARIOS.md` (the qualification matrix of D with
  outcomes), `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed), `v42_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and exactly which items are missing).
