# timeout=30
import ctypes
class _WTSINFO(ctypes.Structure):
    _fields_ = [("State", ctypes.c_int), ("SessionId", ctypes.c_ulong), ("IncomingBytes", ctypes.c_ulong), ("OutgoingBytes", ctypes.c_ulong),
                ("IncomingFrames", ctypes.c_ulong), ("OutgoingFrames", ctypes.c_ulong), ("IncomingCompressedBytes", ctypes.c_ulong),
                ("OutgoingCompressedBytes", ctypes.c_ulong), ("WinStationName", ctypes.c_wchar * 32), ("Domain", ctypes.c_wchar * 17),
                ("UserName", ctypes.c_wchar * 21), ("ConnectTime", ctypes.c_longlong), ("DisconnectTime", ctypes.c_longlong),
                ("LastInputTime", ctypes.c_longlong), ("LogonTime", ctypes.c_longlong), ("CurrentTime", ctypes.c_longlong)]


def session_state():
    """(state, connect time) of this session: state 0 while a remote-desktop client (or the console) is connected; the time changes with
    every new connection. None when it cannot be read (then nothing is concluded from it)."""
    try:
        wts = ctypes.windll.wtsapi32
        buf, n = ctypes.c_void_p(), ctypes.c_ulong()
        if not wts.WTSQuerySessionInformationW(None, 0xFFFFFFFF, 24, ctypes.byref(buf), ctypes.byref(n)):
            return None
        try:
            if n.value < ctypes.sizeof(_WTSINFO):
                return None
            i = ctypes.cast(buf, ctypes.POINTER(_WTSINFO)).contents
            return int(i.State), int(i.ConnectTime)
        finally:
            wts.WTSFreeMemory(buf)
    except Exception:
        return None


class _PT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


def desktop_ready():
    """True while the mouse can be moved. Without a connected client every click raises (2026-11-30: the connection dropped several times)."""
    st = session_state()
    if st is not None and st[0] != 0:
        return False
    p = _PT()
    u = ctypes.windll.user32
    return bool(u.GetCursorPos(ctypes.byref(p))) and bool(u.SetCursorPos(p.x, p.y))


def desktop_lost(before, after, error):
    return before != after or (after is not None and after[0] != 0) or "SetCursorPos" in error or "active desktop" in error


print(session_state(), desktop_ready())
import time; time.sleep(1); print(session_state(), desktop_ready())
import py_compile
py_compile.compile(r'C:\ats\runner_new.py', doraise=True)
print('compiles')
