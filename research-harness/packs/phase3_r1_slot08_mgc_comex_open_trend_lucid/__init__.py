"""Phase 3 MGC study pack."""
import os
from pathlib import Path

# The design sandbox can mount its normal Numba directory read-only. Use the
# same worker's writable scratch space before the harness imports Numba.
if os.getenv("NUMBA_CACHE_DIR") and os.getenv("TMPDIR"):
    _cache = Path(os.environ["NUMBA_CACHE_DIR"])
    _scratch = Path(os.environ["TMPDIR"])
    if _cache.parent == _scratch.parent and not os.access(_cache, os.W_OK):
        os.environ["NUMBA_CACHE_DIR"] = str(_scratch / "numba")
