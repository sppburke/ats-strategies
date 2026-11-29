"""Parse a NinjaScript strategy source for its [NinjaScriptProperty] settings: name, type, display name, group, default."""
import re

# "[NinjaScriptProperty]" on its own or first in a combined list: "[NinjaScriptProperty, Display(...)]"
PROP = re.compile(r"\[\s*NinjaScriptProperty\s*(?:\]|,)(?P<attrs>[^{};]*?)\bpublic\s+(?P<type>[\w.<>]+)\s+(?P<name>\w+)\s*\{", re.S)
DISP = re.compile(r'Display\(([^)]*)\)')


def parse(path):
    src = open(path, encoding="utf-8-sig", errors="replace").read()
    out = []
    for m in PROP.finditer(src):
        a = m.group("attrs") or ""
        name, group = m.group("name"), None
        disp = name
        n = re.search(r'(?<![A-Za-z])Name\s*=\s*"([^"]*)"', a)
        g = re.search(r'GroupName\s*=\s*"([^"]*)"', a)
        if n:
            disp = n.group(1)
        if g:
            group = g.group(1)
        out.append({"name": name, "type": m.group("type"), "display": disp, "group": group})
    # defaults: assignments inside the SetDefaults block
    sd = re.search(r"State\s*==\s*State\.SetDefaults\s*\)\s*\{(.*?)\n\t\t\t\}", src, re.S)
    body = sd.group(1) if sd else src
    for p in out:
        m = re.search(r"(?<![\w.])" + re.escape(p["name"]) + r"\s*=\s*([^;]+);", body)
        v = m.group(1).strip() if m else None
        if v is not None:
            if p["type"] == "bool":
                v = v == "true"
            elif p["type"] == "int":
                try: v = int(v)
                except ValueError: pass
            elif p["type"] == "double":
                try: v = float(v.rstrip("dD"))
                except ValueError: pass
            else:
                v = v.split(".")[-1].strip('"')
        p["default"] = v
    return out


if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]:
        print("==", f)
        for p in parse(f):
            print("  %-26s %-22s default=%-12r display=%r group=%r" % (p["name"], p["type"], p["default"], p["display"], p["group"]))
