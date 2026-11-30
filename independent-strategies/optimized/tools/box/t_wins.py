# timeout=40
import ctypes, win32gui, win32process
u=ctypes.windll.user32
out=[]
def cb(h,_):
    if win32gui.IsWindowVisible(h):
        t=win32gui.GetWindowText(h); r=win32gui.GetWindowRect(h)
        if r[2]-r[0]>0 and r[3]-r[1]>0: out.append((h,t[:60],win32gui.GetClassName(h)[:40],r,win32process.GetWindowThreadProcessId(h)[1]))
win32gui.EnumWindows(cb,None)
for x in out: 
    if "licen" in x[1].lower() or "key" in x[1].lower(): continue
    print(x)
f=win32gui.GetForegroundWindow(); print("foreground",f,win32gui.GetWindowText(f)[:80],win32gui.GetClassName(f)[:40])
print("screen",u.GetSystemMetrics(0),u.GetSystemMetrics(1))
print("keys down:",[k for k in range(1,255) if u.GetAsyncKeyState(k)&0x8000])
