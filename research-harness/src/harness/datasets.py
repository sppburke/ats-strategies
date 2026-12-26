"""Verify exactly the pre-cutoff inputs admitted to a phase, before reservation and scoring."""
import hashlib
from collections.abc import Callable
from pathlib import Path

from . import data, tbbo
from .registry import normalize_phase

PHASE3_BARS = (
    "mes_nt_backadj_dev_2019_20260731.parquet",
    "mes_unadj_dev_2025_20260731.parquet",
    "mgc_nt_backadj_dev_2023_20260731.parquet",
)
TRAIN_BARS = (data.UNADJ_TRAIN.name, data.NT_BACKADJ_TRAIN.name)
PASS1_BARS = (data.UNADJ_PASS1.name, data.NT_BACKADJ_PASS1.name)
MNQ_QUOTES = (tbbo.WINDOWS.name, tbbo.BOUNDARIES.name)
CONTEXT_SUBDIR = "context"
HUB_DAILY = "daily_breadth_vol_context"
HUB_CONTEXT = ("vix_1m", HUB_DAILY)


def context_horizon(name: str, horizon: tuple[str, str]) -> tuple[str, str]:
    """The broader root retains its own permissions for all pre-existing layers."""
    return min(horizon, data.TRAIN_CUTOFF) if name in HUB_CONTEXT else horizon


def context_dir(*, dev_train: bool, pass1_only: bool | None = None) -> Path:
    horizon = data.research_horizon(dev_train=dev_train, pass1_only=pass1_only)
    root = data.STATE_ROOT / "data"
    if horizon == data.PASS1_CUTOFF:
        return root / CONTEXT_SUBDIR / data.PASS1_DIR.name
    return (data.train_dir() if dev_train else root) / CONTEXT_SUBDIR


def _parse_context_manifest(folder: Path) -> tuple[Path, list[list[str]], tuple[str, ...]]:
    if folder.is_symlink() or folder.parent.is_symlink():
        raise ValueError(f"Invalid symlinked context directory: {folder}")
    manifest = folder / "MANIFEST.sha256"
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError(f"Missing or invalid context manifest: {manifest}")
    entries = [line.split() for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not entries or any(len(row) != 2 for row in entries):
        raise ValueError(f"Malformed context manifest: {manifest}")
    names: list[str] = []
    for _, rel in entries:
        rel_path = Path(rel)
        if not rel or rel_path.is_absolute() or ".." in rel_path.parts or len(rel_path.parts) != 1:
            raise ValueError(f"Invalid context entry in {manifest}: {rel!r}")
        names.append(rel)
    if len(set(names)) != len(names):
        raise ValueError(f"Duplicate entries in context manifest: {manifest}")
    return manifest, entries, tuple(names)


def _context_absent(folder: Path) -> bool:
    if folder.is_symlink() or folder.name == data.PASS1_DIR.name:
        return False
    if not folder.exists():
        return True
    # The Pass 1 directory can be the sole child of an otherwise unstaged examination context.
    first = folder / data.PASS1_DIR.name
    return folder == data.STATE_ROOT / "data" / CONTEXT_SUBDIR and first.is_dir() and list(folder.iterdir()) == [first]


def verified_context_hashes(*, dev_train: bool, pass1_only: bool | None = None) -> dict[str, str]:
    """Verify each layer's date and actual session before hashing or mounting it."""
    from . import context

    folder = context_dir(dev_train=dev_train, pass1_only=pass1_only)
    horizon = data.research_horizon(dev_train=dev_train, pass1_only=pass1_only)
    if _context_absent(folder):
        return {}
    _, entries, names = _parse_context_manifest(folder)
    return _verify(folder, entries, names, lambda path: context.check_context_bounds(path, horizon))


def context_data_paths(*, dev_train: bool, pass1_only: bool | None = None):
    """Yield manifest-verified context files plus MANIFEST.sha256 when context/ exists."""
    folder = context_dir(dev_train=dev_train, pass1_only=pass1_only)
    if _context_absent(folder):
        return
    manifest, _, names = _parse_context_manifest(folder)
    for name in names:
        yield folder / name
    yield manifest


def _bar_groups(phase: str) -> dict[Path, tuple[str, ...]]:
    root = data.STATE_ROOT / "data"
    groups = {root: (data.UNADJ_DEV.name, data.NT_BACKADJ_DEV.name)}
    if normalize_phase(phase) == "phase3":
        groups[root / "phase3"] = PHASE3_BARS
    return groups


def worker_data_paths(phase: str):
    """Only these files may be visible inside a network-isolated worker."""
    for folder, names in _bar_groups(phase).items():
        for name in (*names, "MANIFEST.sha256"):
            yield folder / name
    if normalize_phase(phase) != "phase3":
        for name in MNQ_QUOTES:
            yield data.STATE_ROOT / "data" / name
        yield from context_data_paths(dev_train=False)


def _verify(root: Path, entries: list[list[str]], names: tuple[str, ...],
            preflight: Callable[[Path], None] | None = None) -> dict[str, str]:
    if len(entries) != len(names) or any(len(row) != 2 for row in entries) or {row[1] for row in entries} != set(names):
        raise ValueError(f"Expected exactly one digest per file: {names}")
    for name in names:
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or invalid dataset: {name}")
        if preflight is not None:
            preflight(path)
    hashes = {}
    for expected, name in entries:
        with (root / name).open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {name}")
        hashes[name] = actual
    return hashes


def _check_bar_bounds(path: Path, horizon: tuple[str, str]) -> None:
    nt = "backadj" in path.name
    data.check_parquet_bounds(path, horizon, time_col="time" if nt else "ts", timestamp_mode="close" if nt else "open")


def verified_dataset_hashes(phase: str) -> dict[str, str]:
    """Keep the two historical MNQ keys intact and namespace the additional Phase 3 bars."""
    horizon = data.research_horizon(dev_train=False)
    root = data.STATE_ROOT / "data"
    hashes = {}
    for folder, names in _bar_groups(phase).items():
        manifest = folder / "MANIFEST.sha256"
        if folder.is_symlink() or manifest.is_symlink():
            raise ValueError(f"Invalid manifest path: {manifest}")
        entries = [line.split() for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
        for name, digest in _verify(folder, entries, names, lambda path: _check_bar_bounds(path, horizon)).items():
            hashes[str((folder / name).relative_to(root))] = digest
    return hashes


def verified_exam_hashes() -> dict[str, str]:
    """Phase 1 bars and every context layer available to the locked strategy."""
    return {**verified_dataset_hashes("phase1"),
            **{f"context/{k}": v for k, v in verified_context_hashes(dev_train=False).items()}}


def train_data_paths(*, pass1_only: bool | None = None):
    """Only this pass's bounded bars, context and manifests may be exposed to development workers."""
    root = data.train_dir(pass1_only=pass1_only)
    names = PASS1_BARS if root.name == data.PASS1_DIR.name else TRAIN_BARS
    for name in (*names, "MANIFEST.sha256"):
        yield root / name
    yield from context_data_paths(dev_train=True, pass1_only=pass1_only)


def verified_train_hashes(*, pass1_only: bool | None = None) -> dict[str, str]:
    """Verify the physically separated MNQ training slice before admitting a development worker."""
    folder = data.train_dir(pass1_only=pass1_only)
    horizon = data.research_horizon(dev_train=True, pass1_only=pass1_only)
    manifest = folder / "MANIFEST.sha256"
    if folder.is_symlink() or manifest.is_symlink() or not manifest.is_file():
        raise ValueError(f"Missing or invalid dev_train manifest: {manifest}")
    entries = [line.split() for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
    names = PASS1_BARS if horizon == data.PASS1_CUTOFF else TRAIN_BARS
    return _verify(folder, entries, names, lambda path: _check_bar_bounds(path, horizon))


def verified_quote_hashes(phase: str) -> dict[str, str]:
    """The two quote files have published digests outside the bar manifests."""
    if normalize_phase(phase) == "phase3":
        return {}
    published = {f"data/{name}": name for name in MNQ_QUOTES}
    handoff = data.MNQ_PACK / "HANDOFF_TO_LIVE_OPS.md"
    entries = []
    for line in handoff.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] in published:
            entries.append([parts[0], published[parts[1]]])
    return _verify(data.STATE_ROOT / "data", entries, MNQ_QUOTES, tbbo.check_quote_bounds)
