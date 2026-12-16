"""Embedded only in the A10 PowerShell job after flat_state.py."""


def flat_release(directory, expected):
    """Called under the exclusive instance lock. Pin open files through deletion."""
    from contextlib import ExitStack
    import win32file
    root,account = flat_root(directory)
    flat_need(set(expected)=={'log','txt','txt.heartbeat','lock','manual','manual.gate'}, 'missing request')
    with ExitStack() as stack:
        # Only the same switch handle can be marked for deletion. Deny writers and renames.
        for suffix in ('log','txt','txt.heartbeat','manual.gate','manual'):
            path = root/(account+'.'+suffix)
            handle = win32file.CreateFile(str(path), 0x10000 if suffix=='manual' else 0x80000000,
                                          1,None,3,0,None)
            stack.callback(handle.Close)
        flat_need(flat_files(root,account)==expected, 'different stopped inventory')
        time.sleep(20)
        flat_need(flat_files(root,account)==expected, 'state changed during release')
        import ctypes
        from ctypes import wintypes
        dispose = ctypes.WinDLL('kernel32',use_last_error=True).SetFileInformationByHandle
        dispose.argtypes = (wintypes.HANDLE,ctypes.c_int,ctypes.c_void_p,wintypes.DWORD)
        dispose.restype = wintypes.BOOL
        flag = wintypes.BOOL(True)
        flat_need(dispose(int(handle),4,ctypes.byref(flag),ctypes.sizeof(flag)), 'switch release failed')
    flat_need(flat_files(root,account)=={k:v for k,v in expected.items() if k!='manual'}, 'release not verified')
    print('removed: DEMO.manual while holding the instance lock')
