---
name: feature-spec
description: >-
  Plan an unbuilt ats-strategies feature, bug fix, refactor, tooling or
  continuous-integration change, strategy-research infrastructure upgrade, or
  operator procedure as one independently reviewed, implementation-ready GitHub
  issue on sppburke/ats-strategies. Use for feature specifications, design
  before coding, in-cycle inline-remediation deltas, or consolidating review
  feedback into an issue. Do not implement code, execute strategy backtests,
  touch sealed holdout data, or mutate live trading systems.
---

# Feature Specification

Produce one self-contained, high-density, implementation-ready plan (or in-cycle planning delta during `dev-cycle` inline remediation) and stop at the first applicable endpoint:

1. one independently reviewed GitHub issue filed or updated on `sppburke/ats-strategies`;
2. an existing owning issue or pull request verified to cover the request;
3. an evidence-backed no-change result when existing repository tools/code already solve it;
4. the exact reviewed title, body, and filing blocker if publication is outside the request or blocked.

Then stop. Do not implement. `AGENTS.md` applies without restatement.

## 1. Boundaries and evidence-first discovery

Planning authorizes read-only inspection of the repository, hosted GitHub issues/pull requests, and official upstream documentation, plus isolated temporary non-live read-only probes in `/tmp` (cleaned up immediately after) to close evidence gaps. It never authorizes repository edits, live-server mutations, broker contact, or sealed holdout access.

1. Record local `HEAD`, `origin/main`, hosted `main` (`git ls-remote origin refs/heads/main`), clean-tree state, and existing open/closed issues and pull requests on `sppburke/ats-strategies` (using the `sppburke` `gh` fallback in `AGENTS.md` if needed).
2. Read the request, owning code, callers/consumers, tests, configs, workflows, and any cited issue body plus all comments. Preserve the original intent and spirit of the request.
3. Answer explicitly before designing: **Can we accomplish the goal with the tools and data already available?** Name the strongest simpler repository-native reuse and, when underfit is a risk, the strongest complete class-level alternative.

## 2. Close every evidence gap before drafting

Do not leave verifiable lookups undone. Complete both inventories defined in `.agents/skills/plan-review/SKILL.md` §2 before finalizing the design:
- **Material-claim ledger** (every premise affecting behavior, ownership, data, research validity, live safety, continuous integration, operator impact, or proof — resolved from primary evidence);
- **Named-surface inventory** (every referenced file, symbol, command, config key, schema, script, test, package, workflow, and numeric claim verified against disk or live probe; check set claims per member).

**Dependency authorization check:** Prefer stdlib and already-installed packages. Any proposed new third-party dependency must justify why existing packages fail and verify clean Linux binary wheel / lockfile compatibility on the target Python version before approval.

Remove all temporary probe files before finishing. Record genuinely unresolvable external gaps honestly as `Checked / Showed / Unknown / Needed`.

## 3. Choose the minimum-complete, class-level design

- **Solve the class, not one example:** Treat a specific instrument, firm, or failure example as representative of its class unless the owner explicitly directs a narrow exception.
- **Cut bloat and simplify in blast radius:** Prioritize small, surgical changes that delete unnecessary fallbacks, defensive wrappers, duplicate owners, and dead code inside the blast radius.
- **No speculative hardening:** Every added guard, fallback, retry, or validation check must name the concrete failure it prevents and cite a binding contract or direct current-revision evidence in the blast radius.
- **One consolidated plan:** Deliver all requirements in one coherent plan and one phase. Split phases ONLY for a proved independent-deployment, migration, compatibility, or authorization boundary where every intermediate phase leaves the repository and production in a verified safe state.
- **Documentation and main-branch closeout:** Include exact updates to all affected repository documentation (`README.md`, `PROP_FIRM_STRATEGY_MAP.md`, `AGENTS.md`/skills, pack reports/handoffs, and state logs as applicable) plus local and hosted `main` continuous integration.
- **Production operator tasks:** Explicitly list every required production operator task, or state `none`. For any production task (`chi1`, live NinjaTrader 8, live fleet/telemetry), minimize downtime, prefer non-quiescent alternatives whenever safe, respect the `16:00–16:50 CT` CME break for NinjaTrader 8 installs/compiles, checkpoint every step so it is safely resumable across multiple agents, and include verification and rollback.

## 4. Ask only user-owned decisions

Resolve technical questions from repository evidence. Ask the owner (concise plain language, zero acronyms, options with a marked recommendation) only when a choice changes behavior, authority, protected access, sealed holdout handling, compute/host policy, or accepted risk.

## 5. Step back, review independently, and file

Step back and critically audit the full draft before review: Is this the simplest, cleanest, highest-information-density design that completely honors the request? Remove filler and duplication.

Required consolidated issue sections:
- **Intent, after-state, and non-goals** (preserving original spirit);
- **Reuse check** ("Can we accomplish this with existing tools/data?" + rejected simpler/broader alternatives);
- **Verified evidence & resolved decisions** (plus `Checked / Showed / Unknown / Needed` for any remaining gap);
- **Minimum-complete design & surface budget** (exact owned paths, contracts, blast-radius simplifications, dependency proof, documentation updates, failure/recovery semantics, protected/frozen files);
- **Ordered implementation steps & wall-clock-optimized verification** (exact parallel local tests, local continuous integration command, representative non-live end-to-end proof with asserted outputs, hosted `main` CI, and explicit `DO NOT SHIP` gates);
- **Production operator tasks & rollback** (`none` or exact minimal-downtime resumable steps).

### Independent review gate

Submit the exact draft bytes, user intent, repository `HEAD`, and supporting evidence — withholding any desired verdict — to independent read-only adversarial review bound by path to `.agents/skills/plan-review/SKILL.md`. Consolidate accepted findings into one clean body (never contradictory append-only comments). On delta re-reviews, pass the full predecessor bundle (prior artifact, prior findings, and dispositions) and apply `plan-review` §5 anti-churn rules. Obtain independent `approve` on the exact final bytes from **every assigned reviewer AND the main agent reviewer** before filing. If review returns `blocked` or fails to converge after two consecutive delta rounds, stop and escalate the exact blocker or simplification choice to the owner.

### Byte-safe filing on GitHub

1. Recheck open/closed issues and pull requests for duplicates immediately before filing. When updating an existing issue, re-read its `updatedAt`, body, and all comments immediately before editing; if another agent edited or commented since your bind, reconcile and re-verify before overwriting.
2. Write the exact approved body to a temporary file outside the repository and file or edit with `--body-file`.
3. Read the exact hosted body bytes back (`gh issue view <n> -R sppburke/ats-strategies --json body --template '{{.body}}' | sha256sum`) and confirm the hosted SHA-256 equals the approved body SHA-256.
4. On ambiguous create failure, query `gh issue list --state all --limit 200 --json number,title,body,createdAt,url` matching exact title and body SHA-256 before any retry. Delete the temporary body file ONLY AFTER verification or final failure.
5. Post a compact receipt comment:

```text
plan-review-receipt/v1
artifact_sha256: <SHA-256 of exact issue body bytes>
repo_head: <reviewed git HEAD>
verdict: approve
```

Return the hosted issue link and fingerprint, then stop.
