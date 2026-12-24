"""MES momentum research pack."""
import os
from pathlib import Path
import tempfile

# Some worker sandboxes expose the host's Numba cache read-only. Numba needs
# a writable cache even at import time, before the first synthetic test.
_cache = os.environ.get("NUMBA_CACHE_DIR")
if _cache and Path(_cache).is_dir() and not os.access(_cache, os.W_OK):
    os.environ["NUMBA_CACHE_DIR"] = str(Path(tempfile.gettempdir()) / "numba")
