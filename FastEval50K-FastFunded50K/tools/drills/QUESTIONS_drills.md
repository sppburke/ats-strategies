# Owner decisions for the two Simulation drills

The first option in each row is recommended. Confirm these decisions before the relevant evening. The purchase decision is separate. These drills establish the observed connection loss, restart and workspace recovery behavior only. Callback overlap, collection contention and remaining R143 §5 item 4 observations need independent evidence.

| Decision | Recommended | Other option |
|---|---|---|
| Q1. Which evenings? | Use the first two eligible Sun–Thu CT evenings after calibration and ordinary sessions reconcile. Finish D1 and restore the workspace before D2. | Pick two later eligible evenings outside holidays and protected periods. |
| Q2. What entry time? | Use 18:30 CT. | Choose another supported evening bar close. Recalculate all dependent times as described below. |
| Q3. How long after protection is confirmed? | Wait 90 seconds with the same two Working legs and healthy advancing audits. | Choose 60 or 120 seconds within the exit deadline. Loss of qualification resets the wait. |
| Q4. How long should Simulation stay disconnected? | Use 60 seconds from confirmed disconnection. | Choose 45, 90 or 120 seconds, allowing time for verified recovery within the maximum fault interval. |
| Q5. How long should NinjaTrader remain down? | Wait 30 seconds after verified process exit and the offline read. | Choose another bounded delay such as 60 seconds. |
| Q6. Which side? | Use one long micro. | Use one short micro on either evening. |
| Q7. Who resolves open exposure? | The owner remains present, establishes exclusive control, resolves all competing requests and closes any verified residual by hand that evening. Verify flatness and no surviving orders after owner switch-off. | Use emergency tools only for a genuine RECOVERY.md §4 need on a specific owner request. Unattended overnight exposure is unresolved. |
| Q8. Should the watch request the manual switch after a verified open outcome? | Yes. Allow one request. Require D1 acknowledgment or D2 verified shutdown and a present switch. | No. Establish and record independent exclusive authority. Sections 2–4 still apply, including switch and acknowledgment checks where applicable. |
| Q9. Exercise an observation-only startup? | Defer it until ordinary D2 evidence is settled. | Plan a separate run with its own marker, heartbeat, authority and shutdown checks. A refused or observation-only startup cannot inherit D2 success. |
| Q10. Consent to this evening's D2 restart? | Give explicit consent in session only after saving the workspace and confirming it can be restored. Record the time exclusively that evening. | Defer D2. On an unexpected exit dialog leave it untouched, report a fixed refusal and stop. Any owner-directed departure is an exceptional observation. |
| Q11. Can the owner stay and recover independently? | Remain present continuously through exposure resolution, supervise an independent emergency route during disconnection or downtime and be able to log in locally. | Postpone if any of these is unavailable. |
| Q12. What if the bracket closes early or a fault cannot be established? | Restore the workspace and timers, reconcile the actual outcome and repeat on another eligible evening. | Defer the repeat and record the drill as unexercised. |

Use the verified round-turn total and posting model from reconciliation. With execution-reported charges, use the verified total and disable the cash-only debit. With cash-only posting, use the measured debit and require zero reported charges. Unverified posting blocks settlement. Fee settings are evidence, independent of the side decision.

For entry T and a ten-minute hold, set START_BY to T minus 5 minutes 30 seconds, PACE_UNTIL to T minus 3 minutes, WINDOW_OPEN to T minus 30 seconds, ENTRY_LATEST to T plus 3 minutes, EXIT_LATEST to T plus 15 minutes and END_BY to T plus 30 minutes. Shift preparation, coverage and recovery reservations by the same amount. Recalculate the strategy deadline from the actual fill and authorized hold, including any earlier platform cap. READY expires at that deadline.
