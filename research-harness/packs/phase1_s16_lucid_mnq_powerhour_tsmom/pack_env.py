"""Use the local harness and a private Numba cache when its default is read-only."""

import os
from pathlib import Path
import sys
import tempfile

PACK = Path(__file__).resolve().parent
sys.path.insert(0, str(PACK.parent.parent / "src"))
_cache = os.environ.get("NUMBA_CACHE_DIR")
if not _cache or not os.access(_cache, os.W_OK | os.X_OK):
    _temporary_cache = tempfile.TemporaryDirectory(prefix="mnq-powerhour-numba-")
    os.environ["NUMBA_CACHE_DIR"] = _temporary_cache.name
