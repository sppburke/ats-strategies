# Forty-first live-mode review

**Approve v44 as delivered. Approve the tools after three small corrections.** No second review is required.

All testing was offline, read-only, and conducted without other agents. Temporary builds and test outputs used disposable memory.

## 1. Strategy v44

**C4 is implemented exactly. No required strategy fixes.**

The approved v43 source matches R144’s corrected SHA-256. The actual source diff matches the supplied diff byte-for-byte.

The reviewed v44 source and compile manifest agree on the following installation pin.

```text
V44=5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4
```

Both A4 and A11 confirm the qualifying startup sequence. The updated diagnostic reports `CONNECTING AT START: yes` with exit 0 for both reads.

### C4 verification

| Requirement | Finding |
|---|---|
| Exact `Connecting/Connecting` pair | PASS |
| Both bound live services Connected | PASS |
| Before the first timer check begins | PASS |
| Repeated eligible reports share one clearance | PASS |
| No entry, drill submission or managed order action while deferred | PASS |
| Failed first check, renewed pair or genuine disconnect permanently holds | PASS |
| Existing diagnostic text preserved | PASS |
| No unrelated behavioral change | PASS |

The only behavioral edit is at `FastEval50K_v44.cs` lines 6816–6820. The first-check settlement at 6699–6736, permanent loss latch at 6848–6860 and existing order gates remain intact.

Roslyn found 795 string literals in each build. Exactly two changed, both required build prefixes.

### Independent rerun

The complete `verify.sh` rebuild and receipt audit passed. The supplied compilation receipt reports zero errors and warnings. Independent offline C# 7.3 compilation also passed.

| Exercise | Passed |
|---|---:|
| New C4 scenarios | 80/80 |
| Inherited startup scenarios | 72/72 |
| Direct callbacks | 10,741/10,741 |
| Instrumented callbacks | 10,779/10,779 |
| Round43 | 520/520 |
| Multi42 | 520/520 |
| Boundary42 | 136/136 |
| Wednesday calibration | 195/195 |
| Additional independent connection matrix | 7,500/7,500 |

The additional matrix covered all five connection-status values on both reported and live service legs across four configurations and three startup phases. All 68,750 assertions passed.

The corrected v43 negative control reproduced precisely the 42 expected C4 differences. All inherited review suites passed.

### Evaluation regressions

Each configuration processed 2,670,437 bars across 1,965 trading dates.

| Configuration | Trades | Changed fields |
|---|---:|---:|
| Baseline | 3,853 | 0 |
| Documented extreme | 3,853 | 0 |
| Archived queue | 3,853 | 0 |
| Maximum cash-only | 3,853 | 0 |
| Installation queue | 3,853 | 0 |

All five exports matched fresh and archived v43 byte-for-byte.

### Funded v10 chain

| Run | Trades | Simulated payouts | Result |
|---|---:|---:|---|
| Strict through 2020-09-09 | 431 | 0 | COMPLETE |
| Strict full range | 432 | 0 | Existing failure on 2020-09-10 |
| Diagnostic full range | 3,163 | 45 | COMPLETE, four existing exceptions |

All six files matched v43 byte-for-byte. The strict full-range missing-session failure remains unchanged.

## 2. Tool delta

All 26 supplied unified diffs match their underlying files. The four grammar copies are identical.

**The installer changes pass as delivered.** The connection evaluators require the corrections below.

### 2.1 Required — Reject clearances after trading has begun

`log_grammar.py` lines 70–88, all four copies.

The updated grammar checks connection messages in isolation. It accepts a first qualifying deferral and clearance anywhere in the run, including after submission.

I reproduced these false passes using the supplied fixtures.

| History | Delivered | Corrected |
|---|---|---|
| B5 valid startup pair before reservation | PASS | PASS |
| B5 pair after submission | PASS | FAIL |
| B5 deferral before submission, clearance afterward | PASS | FAIL |
| D2 pair after submission | PASS | UNRESOLVED |
| D2 deferral spanning submission | PASS | UNRESOLVED |
| Diagnostic with that late pair | Exit 0 | Exit 3 |

Apply this exact change to `rehearsal_fe`, `cal_fe/tools`, `ord_fe` and `ord_ff`.

```diff
 def conn_problems(lines, scheduled=False):
     out, open_, cleared = [], False, False
+    past_start = False
     for l in lines:
-        if not c_cn(l): continue
+        if not c_cn(l):
+            if not past_start and low(l).startswith((
+                    "recoverymarkerinstalledfor", "submitting",
+                    "entryreturn", "order", "execution", "watchdogstopped")):
+                past_start = True
+            continue
         m, c = CU_RE.match(l), CC_RE.match(l)
```

In the existing clearance branch, insert the additional refusal.

```diff
         elif c:
+            if past_start: out.append("startup clearance after order activity or stop")
             if not open_: out.append("clearance without a permitted deferral: " + l[24:120])
```

This preserves eligible repeated startup reports and skipped drill observations. It introduces no arbitrary timing threshold.

### 2.2 Required — Reject a newly appearing clearance after ordinary startup qualification

`ord_fe/state_eval.py` immediately after line 170 and the approved `ord_ff/state_eval.py` immediately after line 184. Include the latter file in the overlay.

Both ordinary kits accepted a complete deferred pair appended after an already successful START observation, including an otherwise idle session. The previous observation already establishes completion of startup.

Insert immediately after the existing `conn_problems` check in both copies.

```python
    if SETTINGS["previous"]:
        need(not any(CC_RE.fullmatch(l)
                     for l in logs[SETTINGS["previous"]["lines"]:]),
             "connection")
```

Both ordinary kits then rejected the late pair with `connection`. Both retained valid startup qualification and subsequent observations.

### 2.3 Required — Correct the deployed drill paths

`drills/RUNBOOK_drills_fe.md` lines 10 and 66.

Both `D` and `DH` currently point into `bot/impl_drills/drills`. That directory still contains the earlier v43-only baseline validator. It also lacks the sibling `rehearsal_fe` directory required by the updated grammar import.

Replace both occurrences of:

```text
/bot/impl_drills/drills
```

with:

```text
/bot/drills
```

Keep `H` unchanged. Use `BUILD=v44` when deploying v44.

### 2.4 Installer and staging decisions

| Change | Decision |
|---|---|
| Eval replacement from pinned V43, V41 or V40 | PASS |
| Unknown predecessor and downgrade refusal | PASS |
| Absent destination and existing NEW | PASS |
| Replaced-source hash and retry preservation | PASS |
| FastPass, compile, DLL and module checks | Unchanged |
| v44 stager and `review_live41` selection | PASS |
| Existing staging arms | Unchanged |
| Funded installer V44 predecessor | PASS |

The intentionally empty `V44=` must receive the reviewed source hash above before staging.

**Installation constraint:** `install_fe.sh` lines 309–315 retain the fresh-state requirement. Existing FastEval50K DEMO files of the kind shown in A11 will stop step 12 if still present. Preserve that check and the existing state. The step-4 upgrade approval does not establish full-install completion.

### 2.5 Tool verification

I reran the delivered suites and repeated the affected suites with the proposed corrections applied in memory.

| Exercise | Result |
|---|---|
| Connection and caller checks | 255/255 |
| Supplied updated installer cases | 43/43 |
| Expanded installer matrix using actual v44 source | 83/83 |
| Connection-status combinations | 360,000/360,000 |
| Ordinary Eval | 33/33 |
| Ordinary Funded | 64/64 |
| Drill suites | 8/8 |
| Additional D1 embedded SQLite POST cases | 42/42 |
| Historical evaluator replay | 307/307 |
| Calibration evaluator, morning and watch | 57/57, 3/3, 5/5 |
| Funded installer | 97/97 |
| Funded predecessor tests | 17/17 |

All remaining supplied installer, history, reconciliation and staging checks passed.

PowerShell placement was exercised through the offline stand-ins. No installation, Windows execution or provider interaction occurred.

The session can apply §§2.1–2.3 and retain the reproduced adverse cases as confirmation tests. No additional design round is needed.

## 3. Strategy-code approval

| Activity | v44 as delivered |
|---|---|
| Replace corrected v43 at the next installation | **YES** |
| Supervised flat tests | **YES** |
| One-micro DEMO calibration | **YES** |
| Ordinary supervised one-micro DEMO observations | **YES** |
| Ordinary supervised multi-micro DEMO observations | **YES** |

These decisions concern strategy code alone. The existing installation, calibration, reconciliation and supervision prerequisites remain applicable.

RESULT: V44 READY
RESULT TOOLS: DELTA READY AFTER FIXES