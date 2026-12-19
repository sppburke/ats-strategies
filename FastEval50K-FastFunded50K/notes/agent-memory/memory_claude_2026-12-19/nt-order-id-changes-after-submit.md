---
name: nt-order-id-changes-after-submit
description: "NinjaTrader 8.1.9.1 (Simulation): an order's OrderId right after submission is a temporary 32-hex ID; ~0.1 s later it becomes the final numeric ID that the database and tabs keep; checkers must link by the unique order name"
metadata:
  node_type: memory
  type: project
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-18T01:42:46.384Z
---

Seen on the 2026-12-17 DEMO calibration (first real FastEval50K v44 entry). The bot logs `entry return <name> <returned.Id>` right after submission (src v44 line 3064; its order snapshot takes `Id = o.OrderId`). At that moment the order is `Initialized` and the ID is a temporary 32-character lowercase hex. About 0.1 s later the same, uniquely named order shows Submitted/Accepted with the Simulation ID (numeric, e.g. 747786120100). Executions use the numeric ID too. The NinjaTrader database (`Orders.Id` = integer row id, `Orders.OrderId` = final numeric) never stores the temporary ID. The bot handles the change through its ID set and aliases. FPX `returned order <placed.OrderId>` lines (src 6518) use the same submission-time value.

**Why:** the B7 checker (R109 2.9) assumed the return line carried the final ID and failed 1 of 206 checks. That blocked the fee arithmetic, B8, M4 and the swap. The same assumption sat in six checker copies (cal_fe/tools and rehearsal_fe demo_reconcile2.py, drills/drill_reconcile.py, ord_fe and ord_ff state_eval.py, impl_livewatch live_eval.py). The owner chose "Fix everywhere, rerun B7" (decision 26, fix round I177).

**How to apply:** any evidence check that ties a submission-time log line to an order must accept the temporary ID. Link it through the unique order name to exactly one later final ID. Never compare it with the database or tab ID directly. Expect the same on a live connection until real live evidence says otherwise.

Related: [[cutover-live-step-lessons]] (never-run steps fail live), [[nt-chart-job-lessons]], [[fast-pass-50k-takeover]].
