"""MES opening-range fade research pack."""
import os
from pathlib import Path

# The read-only worker can inherit the sweep's cache path. Numba needs a
# writable locator before importing even the shared harness modules.
_cache = os.environ.get("NUMBA_CACHE_DIR")
_scratch = os.environ.get("TMPDIR")
if _cache and _scratch and not os.access(_cache, os.W_OK) and os.access(_scratch, os.W_OK):
    os.environ["NUMBA_CACHE_DIR"] = str(Path(_scratch) / "mes_numba")
