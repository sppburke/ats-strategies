You are reviewing a very small change to an approved installation tool for a NinjaTrader 8 strategy on the owner's own machine
(simulated DEMO account only; no real money, no third-party system). Your current folder holds everything. Work read-only. Do not
start other agents. Do not use the network.

- `stage_fe.sh.approved`: the stager approved by review R138 (`R138_toolsfe.md`, "RESULT: DELTA READY"). It stages a reviewed build
  of FastEval50K for the 16:00 CT installation: it accepts only the builds it pins (v40 through `pins.env`, v39 by its hash),
  checks that the review-pack copy and the implementation copy both have the pinned SHA-256, keeps a copy, places it as the source
  to install and writes `target.env` (NEW, CHECK, BUILD, TAG).
- `stage_fe.sh.proposed` and `stage_fe.diff`: the change. It adds build v41 exactly like v40: its SHA-256 from `pins.env` (`V41=`,
  filled after v41's own code review), review pack `review_live38`, implementation folder `impl_v41`; and the usage texts.
- `pins.env.approved` / `pins.env.proposed` / `pins.diff`: the pin file (V40 is filled; V41 stays empty until v41's review decides).

The owner decided (16 Dec ~09:30) that today's installation is FastEval50K v41 if its single code review finds nothing that blocks
a normal calibration, otherwise v40; the owner also asked to avoid review churn: this is the only review of this change.

Decide: is the change limited to adding v41 in the same way as v40; does it refuse an empty or malformed V41; can it ever stage a
file whose SHA-256 differs from the pin, or change the behaviour for v40 and v39? Report required fixes only for defects the change
introduces, each as an exact small patch. End with exactly one line: `RESULT: DELTA READY`, `RESULT: DELTA READY AFTER FIXES` or
`RESULT: NOT READY`.
