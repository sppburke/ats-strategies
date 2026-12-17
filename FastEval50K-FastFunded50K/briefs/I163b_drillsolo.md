Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO
account only. You edit files in your current folder (`bot/impl_drillsolo`) only: `drills/` is a copy of the deployed drill kit to edit;
`cal_fe/`, `rehearsal_fe/`, `ord_fe/` and `impl_readiness/` are reference copies for the tests (do not edit them). Run offline tests
there only. Do not start other agents. Do not use the network. Run nothing on any machine.

New owner decisions (16 Dec ~21:00, AskUserQuestion, verbatim labels), for the Monday 21 Dec DEMO drills (D1 18:30, D2 ~20:00):
- "Run them without me (Recommended)": the SESSION runs Monday's DEMO drills alone. The owner gives standing consent now for
  Monday's DEMO NinjaTrader restart (D2). The session resolves any leftover DEMO position itself and stops on anything unexpected.
- "Yes, session switches DEMO off (Recommended)": the session switches DEMO rows off, each time only after verifying no open position
  and no working order (the drill rows included).
- Standing owner rule: no desktop or push notifications; report in the session.
Adapt `drills/RUNBOOK_drills_fe.md` and `drills/QUESTIONS_drills.md` (and any drill script whose text or checks require the owner's
presence or hand) to these decisions, nothing else:
1. Remove the owner-presence requirement (RUNBOOK line 9, P2, P7, Q11): the session supervises from ~17:45, with the same independent
   inspection route.
2. D2 consent (P2, D2-0, Q10): the standing consent of decision "Run them without me" (quote it); the session writes
   `owner_restart_consent.ok` in the exact existing format at D2-0, only after saving the workspace and confirming restoration is
   possible (the existing conditions). Recovery logs NinjaTrader in as `lib/nt_recover.sh` did on 11 Dec; a login prompt that remains
   is unexpected: STOP, keep everything, report.
3. Emergency/handoff steps 3-5 and Q7: the session is the designated operator with exclusive authority for a leftover DEMO position or
   order: cancel the independently verified order with the existing staged `order_cancel_any.py`, then `pos_close_dryrun.py` and
   `pos_close_close.py` once, with all existing checks; anything unexpected (another instrument or account, more than one residual,
   an unknown or changed order, a failed or ambiguous tool result, a second attempt) means STOP: no further action, keep the switch,
   report in the session and ask the owner. Step 5: the session switches the drill row off with `rehearsal_fe/disable_row.sh <tag>`
   after the existing exposure checks, then the existing post checks.
4. The one-HOLD-per-evening rule stays. If D1 used it, D2 is deferred unless the owner answers an explicit question authorizing one
   more D2 request; only then the session writes `owner_extra_hold.ok` by hand in the exact format `hold_request.py` checks, and saves
   the owner's verbatim answer beside it. No tool ever creates it.
5. Update the tests that enforce the superseded wording (e.g. `drills/tests/test_policy.py:88-134`: "17:45", "specific owner request",
   "explicit consent", owner presence), each change explained; add checks that the new wording is present and that no step asks for the
   owner's presence or hand on Monday except the extra-HOLD question and an unexpected STOP.
Run all eight suites (`TMPDIR=<your folder>/tmp bash drills/tests/run_all.sh` from your folder) before and after; record exact
commands and totals in `TEST_RESULTS.txt`; write `CHANGES.md` (one unified diff per edited file).
Box rules: never print account names or numbers; never `pkill -f` a pattern in your own command line. End your final message with
"IMPLEMENTED" or "NOT COMPLETE".
