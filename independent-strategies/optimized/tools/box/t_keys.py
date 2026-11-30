# timeout=30
import ctypes, time
u=ctypes.windll.user32
MOD=(0xA0,0xA1,0xA2,0xA3,0xA4,0xA5,0x5B,0x5C,0x10,0x11,0x12)
def down(): return [k for k in MOD if u.GetAsyncKeyState(k)&0x8000]
print("before",down())
for k in MOD:
    if u.GetAsyncKeyState(k)&0x8000: u.keybd_event(k,0,2,0); time.sleep(0.05)
time.sleep(0.2); print("after",down())
