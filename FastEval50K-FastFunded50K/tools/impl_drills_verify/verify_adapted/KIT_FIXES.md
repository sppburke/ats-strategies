# Fixed-kit exceptions

## F6_duplicate_paper · Beyond R150

The fixed job returned 2 and left both five-minute paper charts open. The fake UI recorded exactly `["^i", "Cancel"]`. The single-chart control confirmed that the same template and indicator can reach the chart close.

R150 F6 item 4 says “Refuse unexpected duplicates.” It also says “In `chart_close_paper_drill.py`, refuse zero or multiple candidate windows and verify indicator identity before closing.”

In the fixed job, `inventory()` visits the first candidate and calls `verify()`. Ctrl+I opens its configured indicators and Cancel dismisses that inspection. On encountering the second candidate with the same key, the job refuses before reaching `w.close()`. The reviewed job closes both windows.

The original assertion in `ui.py` requires `rc != 0 and not actions`. It forbids even inspecting the first candidate. R150 requires duplicate refusal and protection against chart closure. It does not require an empty interaction log. I retained the assertion and marked the failure **BEYOND R150 F6**. No key or invocation is filtered, and this remains a counted failure.

No kit change is required by R150 for this result. No kit patch was applied.
