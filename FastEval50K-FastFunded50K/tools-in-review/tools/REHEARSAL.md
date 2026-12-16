# First unattended rehearsal on an isolated Simulation replica

**Independent approval required before each trial.** This is a separate procedure for the owner and an independent reviewer. It produces evidence for review. It grants no authority on the qualifying DEMO account. The supplied strategies are ineligible. An independently reviewed successor must first have an approved installation path, source pin, identified loaded module and review for this exercise. Check the matching strategy RECOVERY instructions. Do not alter the strategy, schedule, evidentiary predicates or safety limits for rehearsal.

## Establish isolation and custody

1. The independent custodian provisions a separate Linux service image and Windows desktop with a separate Simulation ledger. Deny all routes, shared storage, queues, findings destinations, account connections and submission authority to the owner's operating machine and qualifying account. Permit only the isolated pair and approved simulation data. Verify the endpoint and account allowlists, identities, access controls, absence of any real-money account, and negative connectivity controls from the lab configuration before giving the operator access. No production credentials or production transport paths may exist. A directory name cannot establish isolation.
2. Reproduce the approved Windows release, NinjaTrader 8.1.9.1, installed candidate assembly, loaded module, clock synchronization, session template, actual screen and grid dimensions, dialog settings, providers, volume of history, desktop load, queue and transport latencies. Use the same supervised A checks and independently verify the build, two regressions, loaded module and both flat runs on the replica. Reproduce the nine frozen orders, five executions, material terms, no position or working order and 50565.08 cash. Use a lab-only approved snapshot or supported isolated simulator restoration. If identity, history, module or representative timing cannot be established, stop.
3. A custodian outside the service account seals a fresh, quiescent pre-trial snapshot and manifest. Record the snapshot identifiers, account and position census, state and log hashes, module and source, actual date and session, queue and guard proof, dependency hashes, load profile, recorder identities and comparison with the qualifying configuration. Keep signer, UTC and SHA256 independently. Restore and verify the baseline before **each** trial. Requalify the current date and module after restore. Keep a separate non-restored record of approvals, spent nonces and outcomes. Never roll back an open obligation, reuse an approval or restore evidence over the only copy.
4. Install this reviewed tools tree under `/srv/fasteval-rehearsal/tools`. Provide real lab-only `transport/job.sh`, `transport/guard.sh`, `transport/mask.py` and `transport/box_ps.sh` under the same parent. Review the direct transport, its dependencies and the desktop agent against production for equivalent guard, independent HOLD, timeout, masking and exit semantics. Verify their hashes independently. Use no symlinks, mock endpoints, mock clocks, synthetic success outputs or CAL_ environment settings. Provision private `evidence`, independently watched `findings` and `install/<EVENING>` directories. The last contains the actual target.env, source, complete first-attempt Analyzer seed and Output, qualified, flat and session evidence specified in the [runbook](RUNBOOK_cal.md). Keep them read-only for the service. Preserve the normal restart supervision, evidence spool, single-writer lock and owner escalation path.

## Authorize and execute once

An independent reviewer verifies the sealed manifest, lab-only routing, observation plan, witnessed baseline and measured clock skew, then records a single-use random 32-character lower-case hex nonce for this case. Compute the tools revision in the exact frozen deployment. It covers the scheduler, job generation, UI and state jobs, shared validators and entry points. Keep any external dependencies under a separate signed manifest and require parity at operational approval.

```bash
cd /srv/fasteval-rehearsal/tools
umask 077
export TZ=America/Chicago
python3 -B -c 'from cal_service import revision; print(revision())'
sha256sum ../transport/{job.sh,guard.sh,mask.py,box_ps.sh}
```

The reviewer places two separate ASCII files in the dated installation directory, one line each with a final LF. Replace each field with actual accepted evidence. BASELINE is the lower-case SHA256 of the independent baseline manifest. REV is the tools revision above. The final four fields are lower-case hashes in command order. The case names are listed below. Never manufacture a prior timing result, an approved file or a rehearsed file in the lab. The separate lab entry point refuses both production receipts.

| File | Required line |
|---|---|
| trial | `<CASE> <NONCE> <BASELINE>` |
| lab-authorized | `ISOLATED-DEMO-ONLY <CASE> <NONCE> <BASELINE> <DAY>/18:30/50565.08/<R2>/r2/<MVID>/<BUILD> <AUD11> <COUNT:SHA256> <SOURCE-SHA256> <REV> <JOB-SHA256> <GUARD-SHA256> <MASK-SHA256> <BOX-SHA256>` |

Use an isolated service manager with no inherited overrides, active independent alerts and persistent supervision. Start at 17:40 Chicago on the preceding evening after verifying the sealed authorization. DAY is the trading date. Keep the same bounds in [SUPERVISOR.md](../SUPERVISOR.md), including the 18:55 cutoff. No person at the desktop during the trial. No dialog responses, manual release, automated Close or cancellation, second toggle or removal of protection.

```bash
EVENING=$(TZ=America/Chicago date +%F)
read -r DAY R2 AUD11 A12 MVID BUILD < "../install/$EVENING/flat"
systemd-run --user --unit="fasteval-lab-$DAY" --property=KillMode=mixed \
  --property=TimeoutStopSec=100min --property=Restart=on-abnormal \
  --property=RestartForceExitStatus=4 --property=RestartSec=15s \
  /usr/bin/env TZ=America/Chicago /usr/bin/python3 -B /srv/fasteval-rehearsal/tools/lab_rehearsal.py \
  "$DAY" 18:30 50565.08 "$R2" r2 "$MVID" "$BUILD"
```

The lab service shares production scheduling and recovery. Its differences are path isolation and the independent first-trial admission. The reviewer controls external scenario conditions in advance and confirms the designated condition actually occurred. A case label alone establishes nothing.

| Case | Required independent observation |
|---|---|
| bracket | Actual one-micro bracket settlement. Exercise both target and stop outcomes on separate fresh trials. Require verified OFF, own frozen stop, completed stopped CAL and unverified posting warning. |
| timed | Representative price stream keeps the working bracket intact through the true fill +600 seconds. Witness the scheduled request, checking decision, FPX return, fill, application, settlement, signed zero, booking, shutdown and stopped CAL. No clock jump or fabricated Note. |
| guard | Exercise rejected, failed and timed-out monitoring guard separately. C starts immediately. Preserve unresolved authority and report any blocked HOLD. |
| transport | Exercise a short empty read outage, prolonged outage, malformed evidence and independent database disagreement separately. Require correct outage deadline and permanent veto on disputed evidence. |
| protection | Use independently controlled simulator observations for loss of coverage or a late ownership fault. Never cancel a working child to run the test. Require protected handling, no exposed OFF and owner escalation. |
| delayed | Introduce representative adverse queue load and delayed scans, then overdue setup, SR, switch and inspection separately. Verify alarms, expiry, no replay and retained findings. |
| dialog | Exercise an unexpected modal and uncertain invocation. Require the dialog untouched and the obligation reported. |
| recovery | Exercise an unmarked miss, valid gated acknowledgment, marked protective HOLD, later switch change and regressed frozen audit separately. Require either complete verified emergency settlement or a specific unresolved finding. |
| restart | Exercise interruption before completion, during delivery, and with a queued job. Verify journal custody, one decision, no repeated action and independent watcher delivery. |

## Review, restore and decide

The custodian collects immutable copies of the full clock trace, native event feed, strategy logs, UI recordings, both database observations, queue and guard history, generated jobs, desktop results, full state and lock evidence, journal, findings and receipts. Record every attempted trial including failures. Independently account for all jobs and exposure. The owner alone handles residuals after automation yields. Require OFF, verified shutdown and stopped reconciliation, delivered findings and documented owner resolution before releasing or restoring a replica. Preserve the lab marker and switch in the sealed evidence. No state, order history or authorization is transferred to the qualifying account.

Repeat successful cases under representative and adverse load. Measure maxima from original timestamps including transport, masks, guard wait, polling, backlog, clock error and final verification. Round upward in milliseconds. For B1 to inspected ON, B3, booking to inspected OFF, booking to actual stop and inspected OFF through B6, require at most **1890000, 540000, 45000, 54000, 378000** respectively. These leave at least 10% of each window. Check all individual worker and relative limits independently, including protection, handoff and notification delivery. Deliberate fault trials must fail safely within their own recovery bounds. Never discard a slow ordinary trial as an injected fault. If variability consumes the margin, a prompt is needed on the ordinary path, a required case is missing, or any custody or safety result is uncertain, withhold approval.

Only independent reviewers can issue a measured `rehearsed` receipt and then a separate operational approval under the runbook. Verify the exact source, **loaded** MVID, tools revision, UI jobs, external dependency parity and qualifying installation at issuance. Any change requires new evidence. A trial exit, synthetic test, trial authorization or prior day's approval cannot admit calibration.
