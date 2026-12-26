---
name: dev-cycle
description: >-
  Deliver an approved ats-strategies issue or change end to end: plan gate,
  single sibling worktree, durable scratch task list, minimal implementation
  with full documentation updates, parallel local tests and end-to-end
  verification, delta-only adversarial code review, 100% passing local
  continuous integration, single pull request, continuous comment and peer
  pull-request scanning, green hosted GitHub continuous integration on pull
  request and main, production rollout if applicable, issue closure, and
  cleanup. Use for shared code, skills, tooling, workflows, or tracked docs.
  Do not execute strategy sweeps or open sealed holdout data.
---

# Development Cycle

Lifecycle:

`bind & scan -> plan gate -> single worktree -> task list -> implement & update docs -> parallel verify & e2e -> pre-commit audit -> clean local CI -> adversarial review -> 1 PR (Refs #N) -> scan comments/threads/peer PRs -> hosted PR CI green -> resync & squash merge -> hosted main CI green -> prod deploy (if applicable) -> close issue -> cleanup`

`AGENTS.md` applies without restatement. Fail closed on GitHub authority or clean-tree ambiguity. An explicit user stop boundary pauses cleanly with worktree, branch, and evidence preserved.

## 1. Bind authority, scan peers, and verify plan gate

1. Fetch `origin/main` and inspect primary checkout status, `HEAD`, `origin/main`, worktrees, open pull requests, and the driving GitHub issue on `sppburke/ats-strategies` (title, body, all comments, `updatedAt`).
2. **Proactively scan peer pull requests and issue comments:** Check open pull requests for overlapping files or shared contracts and read every comment left by other agents (`gh api --paginate repos/sppburke/ats-strategies/issues/<n>/comments` and `gh api --paginate repos/sppburke/ats-strategies/pulls/<n>/comments`). Coordinate explicitly when overlap exists.
3. **Already-satisfied short-circuit:** If freshly fetched `origin/main` already satisfies the issue's acceptance criteria with verified evidence, record proof on the issue and close out without unnecessary edits.
4. **Plan gate:** For non-trivial or issue-driven work, verify an up-to-date `plan-review-receipt/v1` comment whose `artifact_sha256` matches the current consolidated issue body (`gh issue view <n> -R sppburke/ats-strategies --json body --template '{{.body}}' | sha256sum`), whose `repo_head` has not been invalidated by subsequent changes in the blast radius, and whose comments contain no unconsolidated amendments. Route missing, rejected, or unconsolidated plans through `.agents/skills/feature-spec/SKILL.md` first (or `.agents/skills/plan-review/SKILL.md` if consolidated and merely awaiting review). For small contained changes with no issue, run a direct evidence preflight against intent and reuse.
5. **Create a durable scratch task list** outside the repository tracking every implementation item, documentation update, verification check, review disposition, and operator task.

## 2. Isolate in one sibling worktree

Create **one sibling worktree** and **one dedicated non-tracking feature branch** off freshly fetched `origin/main`:

```bash
git worktree add -b feat/<slug> --no-track ../ats-strategies-wt-<slug> origin/main
```

Keep all work for the plan inside this single worktree until merged and open **exactly one pull request**. Never disturb unrelated work in the primary checkout or other worktrees. (Offline strategy packs under `research-harness/packs/<pack>/` use `research/<pack>` and `--merge` instead — see `AGENTS.md`.)

## 3. Implement minimally, update all docs, and remediate inline

- Implement the smallest complete change that solves the evidenced class, maximizes code/pattern reuse, and simplifies bloat inside the blast radius. Never add speculative hardening, defensive wrappers, or unapproved third-party dependencies.
- **Protected & mirrored surfaces:** Never modify the 41 frozen Monday baseline files under `FastEval50K-FastFunded50K/`, and never commit secrets, `.har` files, raw bars, or scratch outputs. Note that `FastEval50K-FastFunded50K/` has **no tests in `scripts/ci_local.sh`** and is mirrored from sibling `../ats-strategies-backtests/2026-12-14-fast-pass/bot/` (and `PROP_FIRM_STRATEGY_MAP.md` from `../ats-strategies-backtests/NOTES/PROP_FIRM_STRATEGY_MAP.md`) — make and test production bot/tool edits in canonical `bot/`, record that suite's exact output, and export into this reviewed `dev-cycle` worktree PR (never using `NOTES/save_to_repos.sh` to push directly to `main` bypassing local CI and PR review).
- **Mandatory full documentation update (`2026-12-23`):** Update every affected documentation file in the same pull request (`README.md`, `PROP_FIRM_STRATEGY_MAP.md`, `AGENTS.md`/skills, pack reports/handoffs, and state logs as applicable) so documentation never lags code or strategy state.
- **Inline remediation (no issue sprawl):** If you discover a real defect during this cycle that would otherwise become a separate issue, fix it *inside this same development cycle* — overriding the out-of-scope decline rule, consolidating a lightweight `feature-spec` delta into the driving issue body with a delta `plan-review`, implementing, and testing — EXCEPT when remediation requires new owner authorization, live capital action, sealed holdout access, unapproved third-party dependencies, frozen Monday file edits, or a separate CME maintenance deploy window (in which case pause and report to the owner).
- **Update the driving GitHub issue as segments complete,** noting progress, deviations, and inline remediations.

## 4. Parallel verification, end-to-end proof, pre-commit audit, and clean local CI

- **Parallel by default:** `scripts/ci_local.sh` runs test files concurrently inside each suite (`CI_WORKERS`, default `4`) to minimize wall-clock time without sacrificing integrity. Use `--serial` ONLY when concurrency interference is evidenced, and record why. Keep all current and future CI tests parallel-safe and clean-checkout portable (no dependence on untracked `/mnt/data` files unless explicitly guarded).
- **Mandatory end-to-end verification:** Run the plan's representative non-live end-to-end command through real owners and consumers and verify the asserted goal-bearing outputs (not just imports, unit tests, or exit codes).
- **Pre-commit staging audit:** Stage intended paths explicitly by name, inspect `git diff --cached --name-status` and `git status --short` for unintended deletions, renames, binary files, untracked clutter, or frozen Monday files, then commit cleanly.
- **Clean-worktree local CI gate (save GitHub credits):** On a clean worktree (`git status --porcelain` empty) at the exact candidate `HEAD`, run `bash scripts/ci_local.sh --scope auto` (or `--scope all` whenever CI, workflows, contracts, or cross-cutting code changed) and verify exit `0` before EVERY push or retry. Never push to GitHub to "see if CI passes".

## 5. Adversarial code review (delta-only follow-ups)

Review the exact committed diff (`origin/main...HEAD`) with independent read-only subagent reviewer(s) briefed with intent, acceptance criteria, constraints, and diff (withholding verdict). Verify every finding directly against the diff and apply `.agents/skills/plan-review/SKILL.md` §5 anti-churn rules:
- Grade `Blocking` strictly on concrete, realistic failures on changed paths, callers, or binding contracts; record `fixed | declined (evidence/reason) | deferred`.
- Fix all verified realistic `Blocking` findings in one batch, commit cleanly, re-run affected tests + clean-worktree `scripts/ci_local.sh`, and scope follow-up review **strictly to the unreviewed fix delta and affected integration invariants** (full re-review only if scope, architecture, authority, or a shared contract changed).
- Stop on substance once every verified realistic `Blocking` finding is fixed and locally gated.

## 6. Continuous comment/thread scan, single pull request, and hosted CI

1. **Re-scan the driving issue, peer pull requests, and `origin/main` immediately before pushing.** If `origin/main` moved, resync cleanly with `git merge origin/main` (keeping PR history intact for squash merge without force-pushing), re-run affected tests + end-to-end proof + clean-worktree `scripts/ci_local.sh`, and review any non-trivial integration delta.
2. Push the feature branch and open (or update) **one pull request** targeting `main` via a byte-safe `--body-file` outside the repository (delete the temp file after confirming PR body). Use `Refs #<N>` (NOT `Closes #<N>`) so the issue closes only after hosted `main` CI and any live deploy complete. Include: driving issue reference, behavior & documentation summary, exact changed files, local verification commands/results, review dispositions (fixed & declined), production operator tasks (`none` or resumable steps), rollback, and `Shortcuts / hacks taken: none` (or exact exceptions).
3. **Watch hosted GitHub Actions CI to green on the exact head commit** using `gh run watch <run-id> --exit-status` (missing, cancelled, or skipped runs are NOT green). Continuously scan issue comments, pull request comments, AND inline pull request review threads using paginated queries (`gh api --paginate repos/sppburke/ats-strategies/issues/<n>/comments`, `gh api --paginate repos/sppburke/ats-strategies/pulls/<n>/comments`) and respond/remediate accordingly. On any hosted failure, inspect logs, fix root cause, pass clean-worktree `scripts/ci_local.sh`, delta-review, push, and re-verify hosted CI.

## 7. Resync, squash merge, verify hosted `main`, deploy, close issue, and clean up

1. Immediately before merge, re-fetch `origin/main`, re-scan issue comments, PR comments, and inline PR review threads (`--paginate`). If `origin/main` moved since your last test/CI run, resync cleanly (`git merge origin/main`), re-run clean-worktree `scripts/ci_local.sh`, review any non-trivial integration delta, push, and wait for green hosted PR CI before merging. Confirm PR head equals the reviewed/verified commit, then **squash-merge** with `--match-head-commit`.
2. **Verify hosted `main` continuous integration is green** for the exact merge commit (`gh run list` + `gh run watch <run-id> --exit-status`). A development cycle is NOT complete until hosted `main` CI passes. If post-merge `main` CI fails, open one prioritized fix or revert pull request immediately (never push directly to `main`).
3. **Production deployment (when live-deployed code or live fleet/payout policy changed):** Follow `AGENTS.md` standing deployment authority (`2026-12-24`): verified engine/execution-speed/logging/reliability upgrades preserving **bit-exact identical trading signals and financial risk** auto-deploy during verified-flat `16:00–16:50 CT` CME breaks with resumable checkpoints, rollback preserved, and Telegram confirmation; objectively better verified trading strategies, sleeves, sizing rules, or fleet/payout policies (including policy-only changes when no trading C# source changed, or any change altering signals or financial risk) also auto-deploy without extra owner confirmation strictly after clearing every applicable statistical/forward-test, slippage-stress, exact-zero-ruin, candidate-specific Gates A–D parity, independent two-model-family review, clean local/hosted CI, full documentation, and staged rollout gate (`10` dry sessions → `1`-unit `30`-fill calibration with independent broker-sim vs. real-money provenance → registered measured-cost rescore → full size) during verified-flat `16:00–16:50 CT` CME breaks with resumable checkpoints, rollback, and Telegram confirmation. Preserve sealed Phase-1 holdout rules (`registry.unlock_holdout`) and zero research-sandbox deployment authority.
4. **Update and close the driving issue** with the merged commit SHA, pull-request link, local and hosted CI run links, review summary, documentation updates, and operator closeout. If the issue cannot be closed, state explicitly why and what remains.
5. **Clean up safely:**
   - Run `git fetch origin main`. Fast-forward the primary checkout (`git merge --ff-only origin/main`) ONLY if it is clean and currently on `main` (otherwise leave it untouched and report clearly).
   - Remove the sibling worktree (`git worktree remove <path>`) ONLY if clean (never force-remove a dirty worktree).
   - Delete the local feature branch (`git branch -D feat/<slug>`) ONLY after confirming PR state is `MERGED` at that exact commit tip, delete the remote feature branch if still present, and remove temporary scratch files created for this cycle.

## 8. Final report to owner

Report in concise plain language with zero acronyms: what changed (including documentation), pull-request and commit links, local and hosted continuous integration outcomes, review findings fixed and declined, production deployment status, issue closure status, cleanup confirmation, and `Shortcuts / hacks taken: none` (or exact exceptions).
