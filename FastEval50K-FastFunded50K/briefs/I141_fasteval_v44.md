Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and its offline test harness; every account here is
the owner's simulated DEMO account; every "payout", "account", "floor" and "reserve" is a variable of the strategy's own model; no real
account or money is involved.

You are building FastEval50K v44 in your current folder (`bot/impl_v44`) from v43 (`FastEval50K.cs` here = v43 as approved and
installed today, sha256 f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b; its harness `v43_harness.zip`; reviews
`R143_thirty-ninth_review.md` and `R144_review_v43.md`; the go-live analysis `GOLIVE_1216.md`). Work alone: do not start other agents.
Do not use the network.

Exactly one change, go-live item C4 (`GOLIVE_1216.md` C4): tonight's installed-build evidence settles it. The first start of v43 on the
test machine (an empty-schedule `DrillOnly=true` start) logged one startup connection update `Status=Connecting, PriceStatus=Connecting`
with the live services `Connected/Connected`, which v43 deferred (`deferred=True`) and then cleared at the first check ("connection
confirmed, deferred update cleared"); `diag_conn.py` printed `CONNECTING AT START: yes` (1 x Status=Connecting PriceStatus=Connecting |
live Connected/Connected | deferred=True). On 15 Dec two starts of an older build on the same machine received the same event about 5 s
after startup and held permanently. In v43 `OnConnectionStatusUpdate` defers this documented startup pair only when `DrillOnly &&
string.IsNullOrEmpty(DrillTimes)`; any ordinary start (`DrillOnly=false`) or scheduled drill start latches a permanent HOLD instead.
C4's smallest change: "extend the verified-Connected-live pre-first-timer deferral to ordinary starts while keeping genuine
disconnects latched". Apply it to EVERY start (ordinary and scheduled drill), with exactly the existing deferral rules: only the
documented `Connecting/Connecting` pair, only before the first startup check, only while the live services read Connected/Connected,
cleared once by the first check, otherwise the existing HOLD; any other status, any renewed deferral after clearance, any disconnect
or `ConnectionLost` stays an immediate HOLD; no entry, drill or order can be submitted while a deferral is open. Keep every log text
exactly as v43 prints it (the tools parse them). Build label `FastEval50K v44, module <id>, Calculate=OnBarClose`. Nothing else
changes: no other mechanism, property or log path.

Harness: carry every v43 case; add cases for the deferral at an ordinary start and at a scheduled drill start (cleared -> no HOLD and
the first entry or drill only after clearance), the pair persisting past the first check (HOLD), a disconnect or `ConnectionLost`
during the deferral (HOLD), a renewed deferral after clearance (HOLD), and the unchanged empty-schedule case; evaluation regressions
identical (3,853 trades, all configurations) and the funded v10 chain unchanged.
Deliverables: `FastEval50K.cs` (v44, C# 7.3, header listing the change), `CHANGES.md` (the change with lines, and an exact text audit),
`SCENARIOS.md`, `v44_harness.zip`. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
