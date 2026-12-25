"""Verify exactly the pre-cutoff inputs admitted to a phase, before reservation and scoring."""
import hashlib
from pathlib import Path

from . import data, tbbo
from .registry import normalize_phase

PHASE3_BARS = (
    "mes_nt_backadj_dev_2019_20260731.parquet",
    "mes_unadj_dev_2025_20260731.parquet",
    "mgc_nt_backadj_dev_2023_20260731.parquet",
)
TRAIN_BARS = (data.UNADJ_TRAIN.name, data.NT_BACKADJ_TRAIN.name)
MNQ_QUOTES = (tbbo.WINDOWS.name, tbbo.BOUNDARIES.name)
CONTEXT_SUBDIR = "context"


def context_dir(*, dev_train: bool) -> Path:
    base = data.STATE_ROOT / "data" / "dev_train" if dev_train else data.STATE_ROOT / "data"
    return base / CONTEXT_SUBDIR


def _parse_context_manifest(folder: Path) -> tuple[Path, list[list[str]], tuple[str, ...]]:
    if folder.is_symlink():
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


def verified_context_hashes(*, dev_train: bool) -> dict[str, str]:
    """Verify optional context/MANIFEST.sha256 fail-closed whenever the context directory exists."""
    folder = context_dir(dev_train=dev_train)
    if not folder.exists() and not folder.is_symlink():
        return {}
    _, entries, names = _parse_context_manifest(folder)
    return _verify(folder, entries, names)


def context_data_paths(*, dev_train: bool):
    """Yield manifest-verified context files plus MANIFEST.sha256 when context/ exists."""
    folder = context_dir(dev_train=dev_train)
    if not folder.exists() and not folder.is_symlink():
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


def _verify(root: Path, entries: list[list[str]], names: tuple[str, ...]) -> dict[str, str]:
    if len(entries) != len(names) or any(len(row) != 2 for row in entries) or {row[1] for row in entries} != set(names):
        raise ValueError(f"Expected exactly one digest per file: {names}")
    hashes = {}
    for expected, name in entries:
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or invalid dataset: {name}")
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {name}")
        hashes[name] = actual
    return hashes


def verified_dataset_hashes(phase: str) -> dict[str, str]:
    """Keep the two historical MNQ keys intact and namespace the additional Phase 3 bars."""
    root = data.STATE_ROOT / "data"
    hashes = {}
    for folder, names in _bar_groups(phase).items():
        manifest = folder / "MANIFEST.sha256"
        if folder.is_symlink() or manifest.is_symlink():
            raise ValueError(f"Invalid manifest path: {manifest}")
        entries = [line.split() for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
        for name, digest in _verify(folder, entries, names).items():
            hashes[str((folder / name).relative_to(root))] = digest
    return hashes


def train_data_paths():
    """Only these 2019-2023 development files may be visible inside a --dev-train research worker."""
    root = data.STATE_ROOT / "data" / "dev_train"
    for name in (*TRAIN_BARS, "MANIFEST.sha256"):
        yield root / name
    yield from context_data_paths(dev_train=True)


def verified_train_hashes() -> dict[str, str]:
    """Verify the physically separated 2019-2023 MNQ training slice before admitting a --dev-train worker."""
    folder = data.STATE_ROOT / "data" / "dev_train"
    manifest = folder / "MANIFEST.sha256"
    if folder.is_symlink() or manifest.is_symlink() or not manifest.is_file():
        raise ValueError(f"Missing or invalid dev_train manifest: {manifest}")
    entries = [line.split() for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
    return _verify(folder, entries, TRAIN_BARS)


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
    return _verify(data.STATE_ROOT / "data", entries, MNQ_QUOTES)
