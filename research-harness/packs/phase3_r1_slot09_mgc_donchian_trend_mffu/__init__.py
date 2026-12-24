"""MGC Phase 3 research pack."""

import os
from tempfile import TemporaryDirectory


# The design worker can inherit a read-only Numba cache and read-only harness
# sources. Select a private writable fallback before the harness decorators run.
_cache = os.environ.get("NUMBA_CACHE_DIR")
if _cache and os.path.isdir(_cache) and not os.access(_cache, os.W_OK):
    _scratch = TemporaryDirectory(prefix="mgc-numba-")
    os.environ["NUMBA_CACHE_DIR"] = _scratch.name
