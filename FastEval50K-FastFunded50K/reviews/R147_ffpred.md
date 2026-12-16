### 1. Diff scope, `FE_ALLOW` PowerShell validity, and backward compatibility

- **Diff scope:**
  - Both [install_ff_v43pred.diff](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/install_ff_v43pred.diff) and [RUNBOOK_ff_v43pred.diff](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/RUNBOOK_ff_v43pred.diff) match `diff -u` of the corresponding approved vs. proposed files byte for byte, and [install_fe_pins.env.today](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/install_fe_pins.env.today) matches `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_fe/pins.env` byte for byte.
  - [install_ff.sh.proposed](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/install_ff.sh.proposed#L26-L36) is strictly limited to reading `V43` alongside `V41`/`V40` (`unset V40 V41 V43` + 3-line `printf`), extracting `FE_V43` (`sed -n 3p`), validating `FE_V43` against `^[0-9a-f]{64}$`, prepending `FE_V43` to `FE_ALLOW`, and updating the empty-`FE_ALLOW` stop message. `bash -n` passes cleanly.
  - [RUNBOOK_ff.md.proposed](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/RUNBOOK_ff.md.proposed) changes only the three lines ([L19](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/RUNBOOK_ff.md.proposed#L19), [L22](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/RUNBOOK_ff.md.proposed#L22), [L41](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/RUNBOOK_ff.md.proposed#L41)), **but misses a fourth occurrence** on [line 14](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/RUNBOOK_ff.md.proposed#L14) (Procedure row A0, *Pass when*), which still says `` `$B/install_fe/pins.env` has at least one pinned `V41`/`V40` hash `` (see §3).

- **`FE_ALLOW` at step 4 (now [line 85](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/install_ff.sh.proposed#L85) of the proposed file; line 83 was the approved file):**
  `if ($fe -notin @($FE_ALLOW))` is valid PowerShell for every combination of present/empty `(V43, V41, V40)`:
  - **0 present (`(0,0,0)`):** `FE_ALLOW` stays `""`; line 36 stops (`exit 9`) before step 4 is reached.
  - **1 present (`V43`, `V41`, or `V40` alone):** `FE_ALLOW` is `'<h>'` → `@('<h>')` (valid 1-element PowerShell array).
  - **2 present (`V43`+`V41`, `V43`+`V40`, or `V41`+`V40`):** `FE_ALLOW` is `'<ha>', '<hb>'` → `@('<ha>', '<hb>')` (valid 2-element array).
  - **3 present (`V43`+`V41`+`V40`):** `FE_ALLOW` is `'<h3'>`, `'<h1'>`, `'<h0'>` → `@('<h3'>, '<h1'>, '<h0'>)` (valid 3-element array).
  - Command-substitution trailing-newline stripping in `fe_pins=$(...)` preserves leading/middle empty lines whenever a later line is non-empty, and yields empty strings from `sed -n Np` when trailing lines are absent. `${FE_ALLOW:+$FE_ALLOW, }` ensures no leading, trailing, or doubled commas. Strict `^[0-9a-f]{64}$` validation on lines 29–31 ensures no quotes or PowerShell metacharacters can enter `FE_ALLOW`.

- **Behaviour when `V43` is absent or empty:**
  - Unchanged in all valid and invalid-`V41`/`V40` cases: `FE_V43` is `""`, line 31 short-circuits on `[ -z "$FE_V43" ]`, line 33 does not assign `FE_ALLOW`, and lines 34–35 produce the exact same `FE_ALLOW` string and `04_place.ps1` script as [install_ff.sh.approved_r145](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/install_ff.sh.approved_r145#L26-L34). `unset V40 V41 V43` inside the subshell also prevents an exported caller `V43` from leaking.
  - The sole observable change when `V43` is absent/empty is when `V41` and `V40` are *also* absent/empty: it still stops at line 36 with exit 9, now printing `(V43, V41 or V40)` instead of `(V41 or V40)`. *(If `V43` is non-empty and malformed alongside valid `V40`/`V41`, the proposal now stops whereas the approved script ignored `V43` — intended and outside the absent/empty case.)*

---

### 2. Offline test ([test_pred.sh](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/test_pred.sh)) and missing cases

`bash test_pred.sh` exited `0` with:
```text
TOTAL pass=17 fail=0
```

Missing cases (verified by reasoning and in-memory checks; no files edited):
1. **The two remaining non-empty combinations involving `V43`:**
   - `V43` + `V41` with `V40` absent or empty (`fe_pins` is `h1\n\nh3`, exercising `sed -n 3p` across an empty middle line → `ALLOW '$h3', '$h1'`).
   - `V43` + `V40` with `V41` absent or empty (`fe_pins` is `\nh0\nh3`, exercising a leading empty line and skipping line 34 before line 35 joins with `, ` → `ALLOW '$h3', '$h0'`).
2. **All three explicitly empty** (`V40=\nV41=\nV43=\n`), not only a 0-byte `pins.env`.
3. **Caller environment isolation (`unset V43`):** `V43` exported in the outer shell while absent from `pins.env` must neither enter `FE_ALLOW` nor trigger a false `V43 ... is not a sha256` stop.
4. **Additional `V43` validation boundaries & interactions:**
   - 65-char hex (`${h3}a`, verifying the `$` anchor), 64-char non-hex (`g` or single quote `'`), and CRLF (`\r\n`) trailing `\r`.
   - Invalid `V43` alone (without `V40`/`V41`), and valid `V43` paired with invalid `V40` (verifying `V40` still stops).
   - `V43`-only pins on `approved_r145` (confirming the approved script stops where the proposal passes).
5. **Shell options & `pins.env` edge cases:** running the extracted header under `set -uo pipefail` (matching `install_ff.sh` line 8; `test_pred.sh` sets only `set -u`), unreadable or syntax-error `pins.env` (`STOP install_fe/pins.env unreadable`), and a `pins.env` without a trailing newline.

---

### 3. Required fixes

- **[install_ff.sh.proposed](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/install_ff.sh.proposed):** None (no defects).
- **[RUNBOOK_ff.md.proposed](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/RUNBOOK_ff.md.proposed#L14):** Update the missed `V41`/`V40` pin requirement in Procedure row A0 (*Pass when*), which invokes `install_ff.sh 13` via [stage_ff.sh.approved_r145](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/review_ffpred/stage_ff.sh.approved_r145#L45) and currently contradicts lines 19, 22, 41 and `install_ff.sh.proposed:36`:

```diff
--- RUNBOOK_ff.md.proposed
+++ RUNBOOK_ff.md.proposed
@@ -11,7 +11,7 @@
 
 | # | Step | Command | Pass when |
 |---|---|---|---|
-| A0 | Stage the reviewed build before 16:00 (after logging the build choice). | `bash $I/stage_ff.sh v4`, `bash $I/stage_ff.sh v3`, or `bash $I/stage_ff.sh v2`. For `v4` or `v3`, fill `V4=<sha256>` or `V3=<sha256>` in `$I/pins_ff.env` after its review (empty refuses). | `src = <BUILD>` and the installer header test ends `INSTALL <TAG> DONE ...` with no `STOP`. `$I/target.env` holds `NEW` equal to the reviewed SHA-256 (`v2` = `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4`, or `v4`/`v3` from `$I/pins_ff.env`), `CHECK='FastFunded50K <BUILD>, module '`, `BUILD`, and `TAG`. `$B/install_fe/pins.env` has at least one pinned `V41`/`V40` hash. |
+| A0 | Stage the reviewed build before 16:00 (after logging the build choice). | `bash $I/stage_ff.sh v4`, `bash $I/stage_ff.sh v3`, or `bash $I/stage_ff.sh v2`. For `v4` or `v3`, fill `V4=<sha256>` or `V3=<sha256>` in `$I/pins_ff.env` after its review (empty refuses). | `src = <BUILD>` and the installer header test ends `INSTALL <TAG> DONE ...` with no `STOP`. `$I/target.env` holds `NEW` equal to the reviewed SHA-256 (`v2` = `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4`, or `v4`/`v3` from `$I/pins_ff.env`), `CHECK='FastFunded50K <BUILD>, module '`, `BUILD`, and `TAG`. `$B/install_fe/pins.env` has at least one pinned `V43`/`V41`/`V40` hash. |
 | A1 | Launch before 16:00 CT (runs `$I/install_ff.sh` once at 16:00:15 CT; refuses after 16:50 or on weekends). | `bash $I/launch_ff.sh` | Launcher prints `installer exit 0` and the log ends `INSTALL <TAG> DONE ...` with every step passing (below). |
 
 ## What passes (steps 1–12)
```

RESULT: DELTA READY AFTER FIXES
