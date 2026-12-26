"""Host-owned research ledgers, one per phase with shared family alpha spending.

Development workers cannot read host ledgers. The host serializes study allocation
across phases and commits each hash-chained append before releasing the lock.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import math
import os
from collections.abc import Iterable
from contextlib import contextmanager
from datetime import datetime, timezone
from numbers import Integral
from pathlib import Path
from typing import Any

import numpy as np

from .data import FIRST_SESSION, RESEARCH, STATE_ROOT
from .stats import HORIZON, TrialLedger, _hash, _verified_rows

PHASE_CONFIGS = {
    "phase1": "phase1_lucid_mnq",
    "phase2": "phase2_multi_firm",
    "phase3": "phase3_multi_instrument",
}
PHASE_ALIASES = {name: phase for phase, name in PHASE_CONFIGS.items()}
DEFAULT_REGISTRY = STATE_ROOT / "registry" / f"{PHASE_CONFIGS['phase1']}.jsonl"
MNQ_FAMILY = "mnq_incumbent"
MAX_BOOTSTRAP_INDEX_BYTES = 1 << 30
INITIAL_STUDY_S = 4  # V1 Q1-Q3 consumed s=1..3 for MNQ incumbent-family studies.

PRIOR_MNQ_TRIALS: dict[str, int] = {
    "VORB/VBreak2 inner-rule variants": 76_800,
    "DECISION.md account-setting trials": 36_288,
    "R173 comparisons": 92,
    "V1 Q1-Q3 studies": 51,
}

# Conservative family-level closures backed by prior MNQ studies, passive-limit
# TBBO evidence, V1 Q2 ledger, and Phase-1 single-instrument lock.
CLOSED_FAMILIES: dict[str, str] = {
    "vorb_vbreak2_inner_micro_tweaks": "76,800 prior MNQ VORB/VBreak2 inner-rule variants swept",
    "account_setting_grids": "36,288 prior DECISION.md account-setting trials swept",
    "r173_rejected_mnq_rules": (
        "R173_fasteval_sleeve3_non_mnq.md:167-171 — eleven rejected MNQ rules "
        "(momentum, range, impulse, PressureFlow), last-half-hour rule, overnight sweep fades, gap fades"
    ),
    "v1_q2_stuck_relaxation": "V1 Q2 returned KEEP in committed ledger",
    "spd011_passive_breakout_limits": "Passive breakout entries closed for adverse selection",
    "phase1_cross_instrument_es_rty": "Phase 1 locked strictly to single-instrument MNQ on LucidPro $50K",
}

DEFAULT_HOLDOUT = {
    "name": "phase1_mnq_databento_20260801_20261028",
    "sessions_approx": 62,
    "role": "veto_only",
    "max_looks": 1,
}
DISABLED_HOLDOUT = {"enabled": False, "max_looks": 0, "role": "disabled_in_dev_cycle"}


def record_private_state_root(state: Path) -> None:
    """Remember private registries for later launches under a different HARNESS_STATE."""
    root = str(state.resolve())
    if "\n" in root:
        raise ValueError("Private state roots must fit on one line")
    home = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    path = home / "ats-harness/private_state_roots"
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "a+", encoding="utf-8") as roots:
        fcntl.flock(fd, fcntl.LOCK_EX)
        os.fchmod(fd, 0o600)
        roots.seek(0)
        if root not in roots.read().splitlines():
            roots.write(root + "\n")
            roots.flush()
            os.fsync(fd)


def normalize_phase(phase: str) -> str:
    phase = PHASE_ALIASES.get(phase, phase)
    if phase not in PHASE_CONFIGS:
        raise ValueError(f"Unknown research phase {phase!r}")
    return phase


def check_bootstrap_memory(B: int, max_sessions: int, horizon: int, bootstrap_stride: int | None = None) -> None:
    """Cap each paired (B, K, horizon) int64 bootstrap index matrix at 1 GiB."""
    stride = horizon if bootstrap_stride is None else bootstrap_stride
    if any(isinstance(n, bool) or not isinstance(n, Integral) or n <= 0
           for n in (B, max_sessions, horizon, stride)) or stride > horizon:
        raise ValueError("Expected positive B, sessions and horizon, and 1 <= bootstrap_stride <= horizon")
    max_k = (int(max_sessions) + int(stride) - 1) // int(stride)
    index_bytes = int(B) * max_k * int(horizon) * 8
    if index_bytes > MAX_BOOTSTRAP_INDEX_BYTES:
        raise ValueError(
            f"Bootstrap index allocation ({index_bytes} bytes for B={B}, K={max_k}, horizon={horizon}, "
            f"stride={stride}) exceeds MAX_BOOTSTRAP_INDEX_BYTES ({MAX_BOOTSTRAP_INDEX_BYTES})"
        )


def alpha_for_study(s: int) -> float:
    if s < 1:
        raise ValueError(f"study counter s must be >= 1 (got {s})")
    return 0.10 / (s * (s + 1))


def min_bootstrap_for_study(s: int) -> int:
    """Minimum paired bootstrap resamples B so 1/(B+1) stays strictly below alpha_s."""
    if s < 1:
        raise ValueError(f"study counter s must be >= 1 (got {s})")
    return max(1000, int(math.ceil(10 * s * (s + 1))))


def _pid_alive(pid: int | None) -> bool:
    if pid is None or pid <= 0:
        return False
    try:
        os.kill(int(pid), 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def _canon_ledger_path(path: str | Path | None) -> str | None:
    if path is None or not str(path).strip():
        return None
    return str(Path(path).resolve())


def normalize_mechanism_key(mechanism_key: str) -> str:
    norm = " ".join(str(mechanism_key).strip().lower().split())
    if not norm:
        raise ValueError("mechanism_key must be non-empty")
    return norm


def normalize_family(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("Expected a mechanism name")
    return normalize_mechanism_key(value.replace("-", " ").replace("_", " "))


_FAMILY_SEPARATORS = str.maketrans("", "", " _-")


def _compact_family_key(name: str) -> str:
    return normalize_mechanism_key(name).translate(_FAMILY_SEPARATORS)


def discovery_family(value: str) -> str:
    key = normalize_family(value)
    return MNQ_FAMILY if _compact_family_key(key) in (_compact_family_key(MNQ_FAMILY), "incumbentnative") else key


def _check_open_families(state: dict, names: Iterable[str | None]) -> None:
    requested = {_compact_family_key(name) for name in names if name}
    for family in state["closed_families"]:
        if _compact_family_key(family) in requested:
            raise ValueError(f"Family {family!r} is permanently closed")


def params_digest(params: Any) -> str:
    canonical = json.dumps(params, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def check_prior_trials(family: str, count: int) -> None:
    if discovery_family(family) == MNQ_FAMILY:
        if count < sum(PRIOR_MNQ_TRIALS.values()):
            raise ValueError("mnq_incumbent requires >= 113,231 prior trials")
    elif count != 0:
        raise ValueError("Independent families require zero prior trials")


def _check_design(params: dict, *, phase: str, mechanism_key: str, hypothesis_family: str,
                  thresholds: dict[str, float]) -> None:
    expected = dict(phase=phase, mechanism_key=mechanism_key, hypothesis_family=hypothesis_family,
                    thresholds=thresholds)
    required = {"firm", "symbol", "arms", "feeds", "era_bounds", "warmup_sessions", "cost_scenarios",
                "horizon", "B", "seed", "bootstrap_stride", "outlay_budget"}
    missing = required.difference(params)
    if missing:
        raise ValueError(f"Missing reservation design fields: {sorted(missing)}")
    for key, value in expected.items():
        if params.get(key) != value:
            raise ValueError(f"Reservation design disagrees with {key}")
    if not all(params[key] for key in ("firm", "symbol", "arms", "feeds", "era_bounds", "cost_scenarios")):
        raise ValueError("Empty reservation design")


def _check_bootstrap(params: dict, study_s: int, min_b: int) -> None:
    # Both grid loaders admit at most one session per weekday. This upper bound
    # covers every feed without trusting a worker's reported usable session count.
    eras = params.get("era_bounds", {"development": (FIRST_SESSION, RESEARCH[0])})
    if not isinstance(eras, dict):
        raise ValueError("era_bounds must map eras to date pairs")
    max_sessions = 0
    for start, end in eras.values():
        if not start <= end <= RESEARCH[0]:
            raise ValueError("Invalid or post-cutoff era_bounds")
        count = np.busday_count(start, np.datetime64(end, "D") + 1)
        max_sessions = max(max_sessions, int(count))
    b = params.get("B", min_b)
    check_bootstrap_memory(b, max_sessions, params.get("horizon", HORIZON), params.get("bootstrap_stride"))
    if b < min_b:
        raise ValueError(f"Study s={study_s} requires B >= {min_b}")


class Phase1Registry:
    """Host-owned phase registry. The legacy class name and default refer to Phase 1."""

    def __init__(self, path: str | Path | None = None, *, phase: str = "phase1"):
        self.phase = normalize_phase(phase)
        self.name = PHASE_CONFIGS[self.phase]
        state = Path(os.environ.get("HARNESS_STATE", "").strip() or STATE_ROOT)
        self.path = Path(path) if path is not None else state / "registry" / f"{self.name}.jsonl"
        if self.path.stem in PHASE_ALIASES and self.path.stem != self.name:
            raise ValueError(f"Registry phase mismatch: {self.path.name} does not belong to {self.phase}")

    def _verify_phase(self, rows: list[dict]) -> None:
        if rows and (rows[0].get("event") != "GENESIS" or rows[0].get("phase") != self.name):
            raise ValueError(f"Registry phase mismatch: expected GENESIS for {self.name}")

    @contextmanager
    def _admission_lock(self):
        # File locks alone cannot serialize two simultaneous reservations in different phases.
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a+b", buffering=0) as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            rows = _verified_rows(f.read())
            self._verify_phase(rows)

            def append(**fields):
                row = {
                    "seq": len(rows),
                    "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    **fields,
                    "prev_hash": rows[-1]["entry_hash"] if rows else "0" * 64,
                }
                row = json.loads(json.dumps(row, default=str))
                row["entry_hash"] = _hash(row)
                line = json.dumps(row).encode("utf-8") + b"\n"
                end = f.seek(0, os.SEEK_END)
                if f.write(line) != len(line):
                    f.truncate(end)
                    raise OSError("registry row write failed and rolled back")
                os.fsync(f.fileno())
                rows.append(row)
                return row

            yield rows, append

    def _genesis(self, append) -> dict:
        closed = CLOSED_FAMILIES.copy()
        if self.phase == "phase3":
            del closed["phase1_cross_instrument_es_rty"]
        return append(
            event="GENESIS",
            phase=self.name,
            initial_study_s=INITIAL_STUDY_S,
            prior_trials=PRIOR_MNQ_TRIALS,
            prior_trials_total=sum(PRIOR_MNQ_TRIALS.values()),
            closed_families=closed,
            holdout=DEFAULT_HOLDOUT if self.phase == "phase1" else DISABLED_HOLDOUT,
        )

    def init(self) -> dict:
        with self._locked() as (rows, append):
            return rows[0] if rows else self._genesis(append)

    def _rows(self) -> list[dict]:
        if not self.path.exists():
            return []
        with open(self.path, "rb") as f:
            fcntl.flock(f, fcntl.LOCK_SH)
            rows = _verified_rows(f.read())
            self._verify_phase(rows)
            return rows

    def verify_chain(self) -> str:
        rows = self._rows()
        if not rows:
            raise ValueError("Phase1Registry has no genesis row")
        return rows[-1]["entry_hash"]

    def _compute_state(self, rows: list[dict]) -> dict:
        if not rows:
            raise ValueError("Phase1Registry is uninitialized; call init() first")
        self._verify_phase(rows)
        genesis = rows[0]
        closed_families = dict(genesis.get("closed_families", {}))
        seen_cells: dict[tuple[str, str], dict] = {}
        reservations: dict[str, dict] = {}
        holdout_uses: list[dict] = []
        for r in rows[1:]:
            ev = r.get("event")
            if ev == "RESERVE":
                rid = r["reservation_id"]
                cell = (r["mechanism_key"], r["params_hash"])
                seen_cells[cell] = r
                reservations[rid] = {
                    **r,
                    "phase": self.phase,
                    "hypothesis_family": r.get("hypothesis_family", MNQ_FAMILY),
                    "prior_trials_total": r.get("prior_trials_total", genesis["prior_trials_total"]),
                    "state": "OPEN",
                    "pack_ledger_path": _canon_ledger_path(r.get("pack_ledger_path")),
                    "trial_ids": list(r.get("trial_ids", [])),
                }
            elif ev == "BIND_TRIALS":
                rid = r["reservation_id"]
                if rid in reservations:
                    reservations[rid]["pack_ledger_path"] = _canon_ledger_path(r["pack_ledger_path"])
                    reservations[rid]["trial_ids"] = list(dict.fromkeys(
                        reservations[rid]["trial_ids"] + list(r["trial_ids"])
                    ))
            elif ev in ("COMPLETE", "FAIL"):
                rid = r["reservation_id"]
                if rid in reservations:
                    reservations[rid]["state"] = "COMPLETED" if ev == "COMPLETE" else "FAILED"
                    reservations[rid]["verdict"] = r.get("verdict")
            elif ev == "CLOSE_FAMILY":
                closed_families[r["family"]] = r["reason"]
            elif ev == "UNLOCK_HOLDOUT":
                holdout_uses.append(r)
        return {
            "genesis": genesis,
            "closed_families": closed_families,
            "seen_cells": seen_cells,
            "reservations": reservations,
            "open_reservations": {k: v for k, v in reservations.items() if v["state"] == "OPEN"},
            "holdout_max_looks": int(genesis["holdout"]["max_looks"]),
            "holdout_uses": holdout_uses,
        }

    def _phase_states(self, own: dict) -> list[dict]:
        states = [own]
        for phase, name in PHASE_CONFIGS.items():
            if phase != self.phase:
                peer = Phase1Registry(self.path.with_name(f"{name}.jsonl"), phase=phase)
                if peer.path.exists():
                    # Reading an alias of our exclusively locked registry would block on our own lock.
                    if peer.path.samefile(self.path):
                        raise ValueError(f"Registry phase mismatch: {peer.name} aliases {self.name}")
                    states.append(peer._compute_state(peer._rows()))
        return states

    @staticmethod
    def _next_study(states: list[dict], family: str) -> int:
        first = int(states[0]["genesis"].get("initial_study_s", INITIAL_STUDY_S)) if family == MNQ_FAMILY else 1
        last = max((r["study_s"] for state in states for r in state["reservations"].values()
                    if r["hypothesis_family"] == family), default=0)
        return max(first, last + 1)

    def status(self) -> dict:
        rows = self._rows()
        st = self._compute_state(rows)
        next_s = self._next_study(self._phase_states(st), MNQ_FAMILY)
        return {
            "path": str(self.path),
            "chain_head": rows[-1]["entry_hash"],
            "rows": len(rows),
            "next_s": next_s,
            "next_alpha_s": alpha_for_study(next_s),
            "next_min_B": min_bootstrap_for_study(next_s),
            "prior_trials_total": st["genesis"]["prior_trials_total"],
            "total_reservations": len(st["reservations"]),
            "open_reservations": sorted(st["open_reservations"].keys()),
            "closed_families": sorted(st["closed_families"].keys()),
            "holdout_used": len(st["holdout_uses"]),
            "holdout_max_looks": st["holdout_max_looks"],
        }

    def get_open_reservation(self, reservation_id: str) -> dict | None:
        rows = self._rows()
        st = self._compute_state(rows)
        info = st["open_reservations"].get(reservation_id)
        return dict(info) if info is not None else None

    @contextmanager
    def admit_discovery(self, names: Iterable[str]):
        with self._admission_lock():
            _check_open_families(self._compute_state(self._rows()), names)
            yield

    def reserve(
        self,
        mechanism_key: str,
        params: Any,
        *,
        pack_id: str,
        dataset_hashes: dict[str, str],
        code_version: str,
        delta_min: float,
        max_ruin_prob: float,
        max_outlay: float,
        family_tag: str | None = None,
        hypothesis_family: str | None = None,
        quote_hashes: dict[str, str] | None = None,
        require_design: bool = False,
        slot: int | None = None,
        pack_ledger_path: str | Path | None = None,
        owner_pid: int | None = None,
    ) -> dict:
        mkey = normalize_mechanism_key(mechanism_key)
        phash = params_digest(params)
        design = params if isinstance(params, dict) else {}
        family = hypothesis_family if hypothesis_family is not None else design.get("hypothesis_family", MNQ_FAMILY)
        if not isinstance(family, str) or not family.strip():
            raise ValueError("hypothesis_family must be a non-empty name")
        family = normalize_mechanism_key(family)
        exploratory = design.get("exploratory_transfer", False)
        if family != MNQ_FAMILY and (self.phase == "phase1" or design.get("incumbent_descendant")):
            raise ValueError("Phase 1 and incumbent descendants require mnq_incumbent")
        if not code_version or code_version == "unknown" or "+uncommitted" in code_version:
            raise ValueError(f"reserve requires committed code_version (got {code_version!r})")
        if not dataset_hashes:
            raise ValueError("reserve requires non-empty dataset_hashes")
        thresholds = dict(delta_min=float(delta_min), max_ruin_prob=float(max_ruin_prob), max_outlay=float(max_outlay))
        if not all(math.isfinite(v) and v > 0 for v in thresholds.values()) or max_ruin_prob > 1:
            raise ValueError("reserve requires positive delta_min, max_outlay and max_ruin_prob in (0, 1]")
        full_design = require_design or "phase" in design
        if full_design:
            _check_design(design, phase=self.phase, mechanism_key=mkey, hypothesis_family=family, thresholds=thresholds)
        ledger = Path(pack_ledger_path or "")
        pack = ledger.parent.parent
        registered = design.get("runner") == "harness.lucid_bridge.run_phase1_lucid_study"
        ledger_family = family
        if self.phase == "phase1" and (registered or (pack / "DEV_ADMISSION_RECEIPT.json").exists()):
            from .lucid_bridge import verify_phase1_dispatch

            # Direct --reserve-spec callers must pass the same private grade check as the launcher.
            if not registered:
                raise ValueError("Locked Phase-1 packs require the registered study runner")
            if pack.name != pack_id or ledger != pack / "ledger/trials.jsonl":
                raise ValueError("Locked Phase-1 studies require the registered pack ledger")
            verify_phase1_dispatch(pack, design, reservation_hashes=dataset_hashes)
            ledger_family = design.get("discovery_family", family)

        with self._admission_lock(), self._locked() as (rows, append):
            if not rows:
                self._genesis(append)
            st = self._compute_state(rows)
            _check_open_families(st, (mkey, family, family_tag))
            # Cross-worker duplicate key is strictly (mechanism_key, params_hash) independent of study_s.
            if (mkey, phash) in st["seen_cells"]:
                prev = st["seen_cells"][(mkey, phash)]
                raise ValueError(
                    f"Duplicate cell ({mkey!r}, {phash[:12]}) already reserved as {prev['reservation_id']}"
                )
            canon_lp = _canon_ledger_path(pack_ledger_path)
            states = self._phase_states(st)
            for state in states:
                for info in state["reservations"].values():
                    if info["mechanism_key"] == mkey and info["hypothesis_family"] != family:
                        raise ValueError("Known mechanism cannot change hypothesis_family across phases")
                    if canon_lp is not None and info["state"] == "OPEN" and info["pack_ledger_path"] == canon_lp:
                        raise ValueError(
                            f"Pack ledger {canon_lp!r} already has active reservation {info['reservation_id']}"
                        )
            prior = st["genesis"]["prior_trials_total"] if family == MNQ_FAMILY else 0
            check_prior_trials(family, prior)
            if canon_lp and (self.phase != "phase1" or full_design) and Path(canon_lp).exists():
                trials = _verified_rows(Path(canon_lp).read_bytes())
                if trials:
                    check_prior_trials(ledger_family, trials[0]["n_trials"])
            study_s = self._next_study(states, family)
            min_b = min_bootstrap_for_study(study_s)
            _check_bootstrap(design, study_s, min_b)
            rid = f"p{self.phase[-1]}s{study_s:04d}-{pack_id}-{len(rows):05d}"
            metadata = dict(phase=self.phase, hypothesis_family=family, prior_trials_total=prior)
            if exploratory:
                metadata["transfer_status"] = "EXPLORATORY_TRANSFER"
            row = append(
                event="RESERVE",
                reservation_id=rid,
                study_s=study_s,
                alpha_s=alpha_for_study(study_s),
                min_B=min_b,
                mechanism_key=mkey,
                params_hash=phash,
                params=params,
                family_tag=family_tag,
                slot=slot,
                pack_id=pack_id,
                pack_ledger_path=canon_lp,
                dataset_hashes=dataset_hashes,
                code_version=code_version,
                **thresholds,
                owner_pid=int(owner_pid) if owner_pid is not None else None,
                trial_ids=[],
                **(metadata if self.phase != "phase1" or full_design else {}),
                **({"quote_hashes": quote_hashes} if quote_hashes else {}),
            )
            return {**row, **metadata}

    def bind_trials(self, reservation_id: str, pack_ledger_path: str | Path, trial_ids: list[str]) -> dict:
        with self._locked() as (rows, append):
            st = self._compute_state(rows)
            if reservation_id not in st["open_reservations"]:
                raise ValueError(f"Reservation {reservation_id!r} is not open")
            return append(
                event="BIND_TRIALS",
                reservation_id=reservation_id,
                pack_ledger_path=_canon_ledger_path(pack_ledger_path),
                trial_ids=list(trial_ids),
            )

    def complete(
        self,
        reservation_id: str,
        verdict: str,
        metrics: dict[str, Any],
        *,
        status: str = "COMPLETED",
        ledger_head: str | None = None,
    ) -> dict:
        if status not in ("COMPLETED", "FAILED"):
            raise ValueError(f"Unknown status {status!r}")
        with self._locked() as (rows, append):
            st = self._compute_state(rows)
            if reservation_id not in st["open_reservations"]:
                raise ValueError(f"Reservation {reservation_id!r} is not open")
            return append(
                event="COMPLETE" if status == "COMPLETED" else "FAIL",
                reservation_id=reservation_id,
                verdict=verdict,
                metrics=metrics,
                ledger_head=ledger_head,
            )

    def reconcile_abandoned(
        self,
        reservation_id: str | None = None,
        *,
        reason: str = "abandoned_crash",
        force: bool = False,
    ) -> dict:
        """Close confirmed abandoned reservations (dead owner_pid or force) AND their bound open pack trials."""
        reconciled: list[dict] = []
        skipped_active: list[str] = []
        with self._locked() as (rows, append):
            st = self._compute_state(rows)
            targets = (
                {reservation_id: st["open_reservations"][reservation_id]}
                if reservation_id is not None and reservation_id in st["open_reservations"]
                else (dict(st["open_reservations"]) if reservation_id is None else {})
            )
            if reservation_id is not None and not targets:
                raise ValueError(f"Reservation {reservation_id!r} is not open")
            for rid, info in targets.items():
                pid = info.get("owner_pid")
                if not force and _pid_alive(pid):
                    skipped_active.append(rid)
                    continue
                closed_trials: list[str] = []
                ledger_head = None
                lpath = info.get("pack_ledger_path")
                if lpath and Path(lpath).is_file():
                    lp = Path(lpath)
                    recs = [json.loads(ln) for ln in lp.read_text(encoding="utf-8").splitlines() if ln.strip()]
                    opened = {r["trial_id"] for r in recs if r.get("status") == "PRE_REGISTERED"}
                    done = {r["trial_id"] for r in recs if r.get("status") in ("COMPLETED", "FAILED")}
                    bound = set(info.get("trial_ids", []))
                    other_open_same_ledger = any(
                        other_rid != rid and _canon_ledger_path(other_info.get("pack_ledger_path")) == _canon_ledger_path(lpath)
                        for other_rid, other_info in st["open_reservations"].items()
                    )
                    if bound:
                        to_close = sorted((opened - done) & bound)
                    elif not other_open_same_ledger:
                        to_close = sorted(opened - done)
                    else:
                        to_close = []
                    tl = TrialLedger(path=lp)
                    for tid in to_close:
                        tl.complete(tid, {"reconciled_reason": reason}, "FAILED", status="FAILED")
                        closed_trials.append(tid)
                    ledger_head = tl.verify_chain()
                append(
                    event="FAIL",
                    reservation_id=rid,
                    verdict="FAILED",
                    metrics={"reconciled_reason": reason, "closed_pack_trials": closed_trials},
                    ledger_head=ledger_head,
                )
                reconciled.append({"reservation_id": rid, "closed_pack_trials": closed_trials, "ledger_head": ledger_head})
        return {"reconciled": reconciled, "skipped_active": skipped_active, "count": len(reconciled)}

    def unlock_holdout(
        self,
        *,
        owner_approval_token: str,
        candidate_sha: str,
        pack_id: str,
        parity_receipts: dict[str, str],
    ) -> dict:
        if self.phase != "phase1":
            raise ValueError(f"Holdout disabled for {self.phase}")
        if not owner_approval_token or len(owner_approval_token.strip()) < 8:
            raise ValueError("unlock_holdout requires explicit written owner_approval_token")
        if not candidate_sha or "+uncommitted" in candidate_sha or candidate_sha == "unknown":
            raise ValueError(f"unlock_holdout requires frozen committed candidate_sha (got {candidate_sha!r})")
        for gate in ("gate_a", "gate_b", "gate_c"):
            if parity_receipts.get(gate) != "PASS":
                raise ValueError(f"unlock_holdout requires {gate} == 'PASS' (got {parity_receipts.get(gate)!r})")
        with self._locked() as (rows, append):
            st = self._compute_state(rows)
            if len(st["holdout_uses"]) >= st["holdout_max_looks"]:
                raise ValueError("Shared Phase-1 holdout veto budget is already exhausted")
            return append(
                event="UNLOCK_HOLDOUT",
                pack_id=pack_id,
                candidate_sha=candidate_sha,
                owner_approval_sha256=hashlib.sha256(owner_approval_token.encode("utf-8")).hexdigest(),
                parity_receipts=parity_receipts,
            )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harness.registry", description="Host-owned research registry CLI")
    parser.add_argument("--path", type=Path, default=None)
    parser.add_argument("--phase", type=normalize_phase, default="phase1")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("status")
    sub.add_parser("verify")
    rec = sub.add_parser("reconcile")
    rec.add_argument("--reservation-id", default=None)
    args = parser.parse_args(argv)

    reg = Phase1Registry(args.path, phase=args.phase)
    if args.cmd == "init":
        print(json.dumps(reg.init(), indent=2))
    elif args.cmd == "status":
        print(json.dumps(reg.status(), indent=2))
    elif args.cmd == "verify":
        print(reg.verify_chain())
    elif args.cmd == "reconcile":
        print(json.dumps(reg.reconcile_abandoned(args.reservation_id), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
