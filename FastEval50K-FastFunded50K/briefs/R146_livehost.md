You are reviewing the owner's setup and installation notes for a separate Windows machine (a VPS in the Chicago area) that will later
run the owner's own NinjaTrader 8 strategies, FastEval50K (evaluation) and then FastFunded50K (funded), on the owner's own prop-firm
account. Your current folder holds everything. Work read-only. Do not start other agents. Do not use the network.

Context: the owner provides the machine and does every login and credential entry; agents never see credentials and only run the
read-only checks the notes allow. The notes were drafted this morning (`drafts_i128/`, brief `brief_I128.md`) and then adapted to the
owner's answers (`brief_I131.md`, `CHANGES_I131.md`): "Windows VPS (Chicago area)" (the owner first checks the prop firm's checkout and
funded agreements for any VPS clause), "Restricted read-only SSH (Recommended)", "Numeric refusal only (Recommended)" (no
`AllowedAccount` property; the code refuses an account whose name is only digits), "1 micro first, then full size (Recommended)"
(`MaxMicros = 1` for the first live trade, full size only after that trade's fee reconciliation). References in `ref/`: the go-live
analysis `GOLIVE_1216.md`, the current sources `FastEval50K_v43.cs` (approved for DEMO use by `R144_review_v43.md` after one
correction, which this file contains) and `FastFunded50K_v4.cs` (in review), the test box's pins and its DEMO row settings script.
The owner's rule (16 Dec): "Make sure to avoid review churn": this is the only review of these notes; required fixes must be small
and exact (the session applies them, no second review); the rest goes to notes. Real money stays withheld until the owner's explicit
full approval; these notes are prepared ahead of that.

1. `verify_live_install.ps1`: is it strictly read-only (it must change nothing: no writes, no registry, no service or NinjaTrader
   changes), parseable by Windows PowerShell 5.1, and are its checks right (source hash against the pin, compiled DLL, namespace,
   the build line `FastEval50K v43, module <id>, Calculate=OnBarClose` / `FastFunded50K v4, ...`)? Would it print anything private
   (account names or numbers, e-mail, credentials)?
2. `INSTALL_LIVE.md`: do the property settings match the properties, names, types and defaults in the two sources (list every
   mismatch); is `MaxMicros = 1` for the first live trade stated with exactly where it is set and checked, and the change to full size
   only after the fee reconciliation; is the account refusal described as the code does it (`\A[0-9]+\z`, the HOLD text); are the
   first-start, switch-off and evaluation-end procedures consistent with the code (for example `DrillOnly`, `DrillTimes`, the
   startup checks and HOLD texts)? Any step that could place an order the owner did not intend?
3. `SETUP_HOST.md`: is the restricted read-only SSH arrangement really read-only (the allowlist, the key's forced command or
   equivalent, no shell escape), and is everything else right for a VPS (time zone, NinjaTrader 8.1.9.1, data, rollover, isolation,
   backups, no remote desktop left signed in where that matters)? Anything that depends on a local PC that was missed?
4. `OPEN_QUESTIONS.md`: are the four answers recorded exactly, and is every still-open question still open and correctly framed?
5. Privacy: no account numbers or names, e-mail addresses, credentials or provider or product names anywhere.
Required fixes: only errors that could lead to a wrong install, an unintended order, a broken read-only guarantee or a privacy leak,
each as an exact small text patch. End with exactly one line: "RESULT: LIVE HOST NOTES READY", "RESULT: LIVE HOST NOTES READY AFTER
FIXES" or "RESULT: NOT READY".
