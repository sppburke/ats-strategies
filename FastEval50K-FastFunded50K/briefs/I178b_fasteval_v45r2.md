Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and its offline test harness; every account here is
the owner's simulated DEMO account; every "payout", "account", "floor" and "reserve" is a variable of the strategy's own model; no real
account or money is involved.

You are completing FastEval50K v45 in your current folder (`bot/impl_v45b`). `FastEval50K.cs` here = v45 round 1 as reviewed
(sha256 d6dac7df59863b61ed3bdf08341f4d5d55a3cfe1ec41b949d6ed058321ae3e7a; untouched copy `FastEval50K_v45r1_reviewed.cs`; v44 =
`FastEval50K_v44_original.cs`, sha256 5457cd1b...); harness `v45_harness.zip`; round-1 notes `CHANGES_v45r1.md`, `SCENARIOS_v45r1.md`;
the scoped review `R161_v45_review.md` (RESULT: V45 NOT READY); the real 17 Dec evidence `evidence_1217/` (masked). Work alone: do not
start other agents. Do not use the network. The build label stays `FastEval50K v45, module <id>, Calculate=OnBarClose`.

## Owner decisions (17 Dec ~21:48, verbatim labels) on R161's findings

32 "Fix in v45 now (Recommended)" (R161 §1.1, temporary bracket IDs): accept an unfilled bracket's switch from its temporary ID to its
provider ID only with proven identity: same order, unchanged terms, matching parent and quantity, compatible OCO, zero fills, no
competing observation. Every unexplained alias is still refused. (Real log: 18:30:01.235 `retaining account evidence Stop loss <32-hex>
Initialized filled 0` and the same for `Profit target`; the stop's numeric provider ID appears at .284, the target's at .358.)
33 "Fix with strict conditions (Recommended)" (R161 §1.2, isolated PositionAccount reduction): a drop seen in PositionAccount alone becomes
provisional. It blocks exits while any view disagrees, and is released only after all views agree again for a set confirmation period
(choose and justify a concrete period, at least two consecutive agreeing timer samples) with no closing order, execution or fill
anywhere. Any other close evidence keeps the veto (`minimumClosed` semantics otherwise unchanged). (Real log: 18:30:03.016
PositionAccount 0 while strategy, account row and ledger were 1; 1 again at 18:30:14.297.)
34 "Include it now (Recommended)" (R161 §2.4/§3, incomplete fee burst): keep the burst suppression provisional until the cumulative
debit equals the verified filled-quantity fee within 0.005; withhold managed dispatch while the posting is incomplete; restore v44's
second-change hint on expiry or disqualification, including when the next observation is an unchanged cache read; single-posting
behaviour and all independent closing evidence unchanged. Keep the 5 ms bound (R161 §3).

Also apply R161 §5 required fixes 1-3 (harness: Initialized and Submitted in `Stub.cs`, independent bracket-ID transition and
PositionAccount-drop cases, incomplete-burst controls incl. 0.35 + 0.50, an expired unchanged-cache observation and a missing final
component; qualify `SCENARIOS.md`). Leave R161 §6 backlog items alone.

## Constraints

Nothing else changes: calibration/DrillOnly path, record format 9, funded chain, strategy properties, HOLD calls and every existing log
text (add a new log line only if unavoidable, list it). Evaluation regressions identical (3,853 trades, all configurations). Carry every
v44 and v45-round-1 case. Prove each change with cases that FAIL on `FastEval50K_v45r1_reviewed.cs` and pass on yours: the exact 17 Dec
staggered bracket transition (stop provider ID first, target still temporary) then timer and slot-end due -> the managed exit dispatches;
adverse alias cases (changed terms, other parent, quantity, OCO, a fill, a competing observation) -> still refused; the 18:30:03 blip
followed by agreement -> exits released after the confirmation period; blip plus any closing evidence -> veto kept; incomplete bursts ->
dispatch withheld then v44 hint on expiry. If the harness needs a writable home, use `HOME=/tmp/h DOTNET_CLI_HOME=/tmp/h` with the SDK at
`/home/<user>/.dotnet-sdk` (if /tmp is read-only, build in memory as R161 did and say so).
Deliverables here: `FastEval50K.cs` (v45 final, C# 7.3, header listing round 1 + round 2), `CHANGES.md` (round-2 delta with line numbers,
plus the cumulative v44 -> v45 log-text audit), `SCENARIOS.md`, `v45_harness.zip` (updated), and the section "Calibration evidence for
v45" restated. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
