"""V1 MNQ research and C# parity harness.

Exports load on first use. The Databento interpreter that slices TBBO has no Numba, so importing the package must not
need it.
"""
from importlib import import_module

_EXPORTS = {
    'data': ('CME_HALF_DAYS', 'BarGrid', 'QuarantineError', 'cme_session_end', 'is_shortened_session',
             'load_bardump_csv', 'load_nt_backadj', 'load_unadj_dev', 'write_bars_bin'),
    'signals': ('EVENT_COLUMNS', 'build_events', 'compute_s6_signals', 'compute_vbreak2_signals',
                'compute_vorb_signals', 'compute_yardstick'),
}
_MODULE_OF = {name: module for module, names in _EXPORTS.items() for name in names}
__all__ = sorted(_MODULE_OF)


def __getattr__(name: str):
    if name not in _MODULE_OF:
        raise AttributeError(f'module {__name__!r} has no attribute {name!r}')
    return getattr(import_module(f'.{_MODULE_OF[name]}', __name__), name)
