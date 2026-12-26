---
name: plan-review
description: >-
  Adjudicate one exact, unimplemented ats-strategies plan, local draft, or
  GitHub issue for intent accuracy, evidence integrity, minimum-complete reuse,
  simplicity, wall-clock efficiency, research validity, and operational safety.
  Returns approve, approve with revisions, reject, or blocked with exact deltas
  and one consolidated proposed revision when revisions are required. Strictly
  read-only: never edits repository files, GitHub issues, or live systems,
  never implements, and never launches nested plan reviews.
---

# Plan Review

Strictly read-only adversarial adjudication of one unimplemented plan (either a hosted GitHub issue or an unfiled local draft). Never modify repository files, the plan artifact, GitHub issues, or live systems; never implement code; never touch sealed holdout data; never recursively launch another plan review. Isolated temporary read-only probes in `/tmp` are permitted when needed to verify a claim and must be deleted immediately after. `AGENTS.md` applies without restatement.

## 1. Bind the exact artifact and comments

- Bind the exact consolidated plan body (local draft bytes OR hosted GitHub issue on `sppburke/ats-strategies`, fetching title, body, all comments, state, labels, `updatedAt`, and URL).
- Disposition every substantive unresolved comment point; contradictory append-only amendments cannot earn approval until consolidated into the body. Missing body means `blocked`.
- If an existing `plan-review-receipt/v1` comment is present, check whether its `artifact_sha256` and `repo_head` still match the current body and repository `HEAD`.
- Record `artifact_sha256`, local `HEAD`, `origin/main`, hosted `main` (`git ls-remote origin refs/heads/main`), and clean-tree state. Inspect actual owning code, tests, callers, workflows, and configs directly rather than trusting prose.

## 2. Complete both inventories before verdict

Finish both inventories completely before issuing a verdict (never stop at the first defect):

1. **Material-claim ledger (`N = S + C + G`):** enumerate every premise that can change behavior, ownership, contracts, data, research validity, live safety, continuous integration, operator downtime, or proof. Precommit a falsifier and resolve each to `supported`, `contradicted`, or `evidence-gap` from primary repository evidence or safe read-only probes.
2. **Named-surface inventory (`X/Y`):** verify every cited file path, symbol, command, config key, schema, workflow, numeric claim, and frozen/protected surface. Check set claims per member.

On a valid delta re-review (§5), both inventories cover only the admitted delta and directly affected integration invariants.

## 3. Challenge reuse, simplicity, phase boundaries, and wall-clock cost

Answer explicitly: **Can we accomplish the goal with the tools and data already available?**

- Compare against (a) the strongest simpler repository-native reuse and (b) the strongest complete class-level design when the proposal risks hard-coding an example or duplicating ownership.
- **Cut bloat & speculative hardening:** Challenge every new file, abstraction, script, wrapper, fallback, retry, dependency, phase, and follow-up. Flag speculative hardening unsupported by a binding contract or direct current-revision evidence in the blast radius.
- **Simplify in blast radius:** Identify repo code inside the blast radius that should be simplified or deduplicated alongside the change.
- **Multi-phase boundary test:** If split into phases, verify the boundary is justified (deployment, compatibility, or owner authority) and that every intermediate phase leaves the repository and production in a verified safe state.
- **Wall-clock & documentation discipline:** Verify parallel local/hosted tests where safe, clean-checkout portability, and full updates to all affected documentation.
- **Integrated proof bar:** Any runtime- or workflow-changing plan must specify a representative non-live end-to-end command, inputs, and asserted goal-bearing outputs through real owners and consumers (imports, unit tests, or exit codes alone are `Blocking`).

## 4. Apply proportional domain gates

Audit only domains the plan touches:
- **Archive & retrieval (`src/ats/`):** HAR/secret exclusion, index freshness (`ats verify`), untrusted read-only `downloads/`, protected `.dll` licensing rules.
- **Research harness & strategy studies (`research-harness/`):** `sandbox.sh` isolation, 3-way split firewall (`TRAIN_CUTOFF = 2023-12-31` for `--dev-train`, `2024-01-01..2026-07-31` for lead-only `private_exam`, and `2026-08-01+` sealed holdout veto `RESEARCH` cutoff), causal `generate_events` + per-`(sleeve, side)` perturbation & NaN-truncated probes, whole-tick math, append-only `TrialLedger`, Romano-Wolf / BH-FDR / `alpha_s` / bootstrap `B` sizing, candidate-specific Gates A–D parity, honest retrospective-snooping accounting (`>= 113,231` prior MNQ trials for incumbent descendants), and `fleet_sim` vs `DirectAccountConfig` boundaries.
- **Live NinjaTrader 8 / Fleet / Telemetry (`FastEval50K-FastFunded50K/`):** 41 frozen Monday files untouched, canonical `bot/` edit-and-mirror flow, zero secret/IP/account leaks, `16:00–16:50 CT` CME break discipline, minimal-downtime resumable operator tasks, rollback clarity.
- **Continuous integration & agent contracts:** local `scripts/ci_local.sh` matches hosted `.github/workflows/ci.yml`, clean-checkout passability without untracked `/mnt/data` files, valid workflow YAML, relative symlinks (`CLAUDE.md -> AGENTS.md`, `.claude/skills/*`).

## 5. Anti-churn convergence rules

Report compliance explicitly in every round:

1. **Realistic-impact calibration:** Grade `Blocking` ONLY for concrete, reachable failures on well-formed inputs or ordinary failures with material consequence to correctness, research validity, live safety, protected state, contracts, or authoritative proof. Contrived faults, malformed never-observed inputs, and synthetic harness attacks are at most **`Consider`** (never `Blocking` or `Should Fix`), except when demonstrating a realistic path to live capital loss, secret exposure, or holdout corruption.
2. **Delta-only re-reviews:** Round 1 is full. Subsequent rounds require the predecessor bundle (prior artifact, prior findings, and dispositions); if omitted, expand to a full Round 1 review. With a valid predecessor bundle, review ONLY prior dispositions, the exact net delta between fingerprints, and unchanged text whose meaning the delta alters — never re-open settled sections unless the delta materially changes scope, architecture, authority, or a shared contract.
3. **Explicit declined dispositions:** Record every finding as `accepted`, `declined`, or `deferred` with a one-line evidence reason for declines; declined items stay closed unless new real evidence emerges.
4. **Anti-wrapper churn:** Fix owning behavior directly; reject wrapper shells or defensive patches stacked to appease prior comments.
5. **Surface-budget drift check:** Round 1 sets the justified surface budget. Flag scope/file/mechanism creep on re-reviews; if two consecutive rounds mainly debate prior-round additions, stop iterating and recommend simplifying or cutting scope.

## 6. Severities and verdict precedence

- **Blocking:** proved material defect in intent, correctness, research validity, live safety, protected state, contract, rollback, or authoritative proof. Every contradicted material claim is `Blocking`.
- **Should Fix:** non-material exact correction to clarity, ownership, comment reconciliation, or handoff quality.
- **Consider:** optional simplification, trade-off, or non-realistic synthetic note (non-gating).
- **Evidence Gap:** unresolved proof state (`Checked / Showed / Unknown / Needed`), tracked separately.

Every `Blocking` and `Should Fix` finding cites primary evidence and supplies one minimal structured delta (`operation: add|replace|delete|move`, `target`, `anchor`, `supersedes`, `replacement`).

Verdict precedence: (1) any `Blocking` or contradicted material claim → **`reject`**; (2) else any exhausted material `Evidence Gap` → **`blocked`**; (3) else any `Should Fix` → **`approve with revisions`**; (4) else → **`approve`**. The caller coordinates unanimous independent `approve` across all assigned reviewers and the main agent reviewer on the exact final artifact fingerprint.

## 7. Output contract

Return concisely with high information density:
- **Coverage & Fingerprints:** `material claims (N = S + C + G)`, `named surfaces (X/Y)`, `artifact_sha256`, `repo_head`, `round` (`full` or `delta`).
- **Verdict:** `approve | approve with revisions | reject | blocked` + one-sentence justification.
- **Reuse & Simplicity Check:** answer to *"Can we accomplish the goal with tools and data already available?"*, strongest simpler reuse, strongest complete class-level design, complexity (`under-engineered | minimum-complete | over-engineered`), and blast-radius simplifications.
- **Findings (`Blocking` / `Should Fix` / `Consider`):** omit empty sections; include trigger, realistic impact, evidence, and structured delta.
- **Evidence Gaps:** `None` or `Checked / Showed / Unknown / Needed`.
- **Anti-Churn Compliance:** round, reviewed delta fingerprint, dispositions with declined reasons, and surface-budget drift.
- **Proposed Revision:** `none (approved as written)` on `approve`; otherwise one complete consolidated revision incorporating all required deltas with superseded text removed and unresolved owner choices marked as stop questions.
