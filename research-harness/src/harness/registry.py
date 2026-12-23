"""Host-owned, hash-chained Phase-1 research registry (R4).

Stores tested-cell reservations, family alpha-spending counter `s`, closed dead-end
families, and the single shared Phase-1 holdout veto lock in one `flock`-protected,
`fsync`-committed append-only JSONL ledger reusing `stats._hash` and `_verified_rows`.

Workers receive this file read-only; mutations occur strictly at the trusted host boundary.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import math
import os
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .data import STATE_ROOT
from .stats import TrialLedger, _hash, _verified_rows

DEFAULT_REGISTRY = STATE_ROOT / "registry" / "phase1_lucid_mnq.jsonl"
INITIAL_STUDY_S = 4  # V1 Q1-Q3 consumed s=1..3 for MNQ incumbent-family studies.

PRIOR_MNQ_TRIALS: dict[str, int] = {
    "VORB/VBreak2 inner-rule variants": 76_800,
    "DECISION.md account-setting trials": 36_288,
    "R173 comparisons": 92,
    "V1 Q1-Q3 studies": 51,
}

# Conservative family-level closures backed by R173_fasteval_sleeve3_non_mnq.md:167-171,
# SPD-011 TBBO study, V1 Q2 ledger, and Phase-1 single-instrument lock.
CLOSED_FAMILIES: dict[str, str] = {
    "vorb_vbreak2_inner_micro_tweaks": "76,800 prior MNQ VORB/VBreak2 inner-rule variants swept",
    "account_setting_grids": "36,288 prior DECISION.md account-setting trials swept",
    "r173_rejected_mnq_rules": (
        "R173_fasteval_sleeve3_non_mnq.md:167-171 — eleven rejected MNQ rules "
        "(momentum, range, impulse, PressureFlow), last-half-hour rule, overnight sweep fades, gap fades"
    ),
    "v1_q2_stuck_relaxation": "V1 Q2 returned KEEP in committed ledger",
    "spd011_passive_breakout_limits": "Real CME TBBO study proved -$18 to -$227/yr EV (missed winners earn 5.74x filled)",
    "phase1_cross_instrument_es_rty": "Phase 1 locked strictly to single-instrument MNQ on LucidPro $50K",
}

DEFAULT_HOLDOUT = {
    "name": "phase1_mnq_databento_20260801_20261028",
    "sessions_approx": 62,
    "role": "veto_only",
    "max_looks": 1,
}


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


def params_digest(params: Any) -> str:
    canonical = json.dumps(params, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class Phase1Registry:
    """Single host-owned, hash-chained append-only JSONL registry for Phase 1."""

    def __init__(self, path: str | Path | None = None):
        if path is None:
            env_state = os.environ.get("HARNESS_STATE", "").strip()
            self.path = (Path(env_state) / "registry" / "phase1_lucid_mnq.jsonl") if env_state else DEFAULT_REGISTRY
        else:
            self.path = Path(path)

    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a+b", buffering=0) as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            rows = _verified_rows(f.read())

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

    def init(self) -> dict:
        with self._locked() as (rows, append):
            if rows:
                return rows[0]
            return append(
                event="GENESIS",
                phase="phase1_lucid_mnq",
                initial_study_s=INITIAL_STUDY_S,
                prior_trials=PRIOR_MNQ_TRIALS,
                prior_trials_total=sum(PRIOR_MNQ_TRIALS.values()),
                closed_families=CLOSED_FAMILIES,
                holdout=DEFAULT_HOLDOUT,
            )

    def _rows(self) -> list[dict]:
        if not self.path.exists():
            return []
        with open(self.path, "rb") as f:
            fcntl.flock(f, fcntl.LOCK_SH)
            return _verified_rows(f.read())

    def verify_chain(self) -> str:
        rows = self._rows()
        if not rows:
            raise ValueError("Phase1Registry has no genesis row")
        return rows[-1]["entry_hash"]

    def _compute_state(self, rows: list[dict]) -> dict:
        if not rows or rows[0].get("event") != "GENESIS":
            raise ValueError("Phase1Registry is uninitialized; call init() first")
        genesis = rows[0]
        closed_families = dict(genesis.get("closed_families", {}))
        next_s = int(genesis.get("initial_study_s", INITIAL_STUDY_S))
        seen_cells: dict[tuple[str, str], dict] = {}
        reservations: dict[str, dict] = {}
        holdout_uses: list[dict] = []
        for r in rows[1:]:
            ev = r.get("event")
            if ev == "RESERVE":
                rid = r["reservation_id"]
                s = int(r["study_s"])
                next_s = max(next_s, s + 1)
                cell = (r["mechanism_key"], r["params_hash"])
                seen_cells[cell] = r
                reservations[rid] = {
                    **r,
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
            "next_s": next_s,
            "closed_families": closed_families,
            "seen_cells": seen_cells,
            "reservations": reservations,
            "open_reservations": {k: v for k, v in reservations.items() if v["state"] == "OPEN"},
            "holdout_max_looks": int(genesis["holdout"]["max_looks"]),
            "holdout_uses": holdout_uses,
        }

    def status(self) -> dict:
        rows = self._rows()
        st = self._compute_state(rows)
        next_s = st["next_s"]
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
        slot: int | None = None,
        pack_ledger_path: str | Path | None = None,
        owner_pid: int | None = None,
    ) -> dict:
        mkey = normalize_mechanism_key(mechanism_key)
        phash = params_digest(params)
        if not code_version or code_version == "unknown" or "+uncommitted" in code_version:
            raise ValueError(f"reserve requires committed code_version (got {code_version!r})")
        if not dataset_hashes:
            raise ValueError("reserve requires non-empty dataset_hashes")
        if delta_min <= 0 or not (0 < max_ruin_prob <= 1) or max_outlay <= 0:
            raise ValueError("reserve requires positive delta_min, max_outlay and max_ruin_prob in (0, 1]")

        with self._locked() as (rows, append):
            if not rows:
                append(
                    event="GENESIS",
                    phase="phase1_lucid_mnq",
                    initial_study_s=INITIAL_STUDY_S,
                    prior_trials=PRIOR_MNQ_TRIALS,
                    prior_trials_total=sum(PRIOR_MNQ_TRIALS.values()),
                    closed_families=CLOSED_FAMILIES,
                    holdout=DEFAULT_HOLDOUT,
                )
            st = self._compute_state(rows)
            if family_tag and family_tag in st["closed_families"]:
                raise ValueError(f"Family {family_tag!r} is permanently closed: {st['closed_families'][family_tag]}")
            if mkey in st["closed_families"]:
                raise ValueError(f"Mechanism {mkey!r} matches closed family: {st['closed_families'][mkey]}")
            # Cross-worker duplicate key is strictly (mechanism_key, params_hash) independent of study_s.
            if (mkey, phash) in st["seen_cells"]:
                prev = st["seen_cells"][(mkey, phash)]
                raise ValueError(
                    f"Duplicate cell ({mkey!r}, {phash[:12]}) already reserved as {prev['reservation_id']}"
                )
            canon_lp = _canon_ledger_path(pack_ledger_path)
            if canon_lp is not None:
                for open_rid, open_info in st["open_reservations"].items():
                    if _canon_ledger_path(open_info.get("pack_ledger_path")) == canon_lp:
                        raise ValueError(
                            f"Pack ledger {canon_lp!r} already has active reservation {open_rid}"
                        )
            study_s = st["next_s"]
            rid = f"p1s{study_s:04d}-{pack_id}-{len(rows):05d}"
            return append(
                event="RESERVE",
                reservation_id=rid,
                study_s=study_s,
                alpha_s=alpha_for_study(study_s),
                min_B=min_bootstrap_for_study(study_s),
                mechanism_key=mkey,
                params_hash=phash,
                params=params,
                family_tag=family_tag,
                slot=slot,
                pack_id=pack_id,
                pack_ledger_path=canon_lp,
                dataset_hashes=dataset_hashes,
                code_version=code_version,
                delta_min=float(delta_min),
                max_ruin_prob=float(max_ruin_prob),
                max_outlay=float(max_outlay),
                owner_pid=int(owner_pid) if owner_pid is not None else None,
                trial_ids=[],
            )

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
    parser = argparse.ArgumentParser(prog="harness.registry", description="Host-owned Phase-1 registry CLI")
    parser.add_argument("--path", type=Path, default=DEFAULT_REGISTRY)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    sub.add_parser("status")
    sub.add_parser("verify")
    rec = sub.add_parser("reconcile")
    rec.add_argument("--reservation-id", default=None)
    args = parser.parse_args(argv)

    reg = Phase1Registry(args.path)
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
