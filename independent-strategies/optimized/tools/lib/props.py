"""Parse a NinjaScript strategy source for its [NinjaScriptProperty] settings: name, type, display name, group, default."""
import re

# Strings and comments are masked, so their brackets, commas and names never match code.
NONCODE = re.compile(r"""//[^\n]*|/\*.*?\*/|@"(?:""|[^"])*"|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'""", re.S)
# the marker anywhere in an attribute list: "[NinjaScriptProperty]", "[NinjaScriptProperty, Display(...)]", "[Range(1, 5), NinjaScriptProperty]"
MARKER = re.compile(r"[\[,]\s*NinjaScriptProperty\s*(?=[,\]])")
# the attribute sections immediately before one property; a member boundary ({, } or ;) stops the match
PROP = re.compile(r"(?P<attrs>\[[^{};]*?\])\s*public\s+(?P<type>[\w.<>]+)\s+(?P<name>\w+)\s*\{", re.S)
DISP = re.compile(r'Display\(([^)]*)\)')
STRDEF = r"(@\"(?:\"\"|[^\"])*\"|\"(?:\\.|[^\"\\])*\")"


def parse(path):
    src = open(path, encoding="utf-8-sig", errors="replace").read()
    out = []
    code = NONCODE.sub(lambda m: " " * len(m.group()), src)
    for m in PROP.finditer(code):
        if not MARKER.search(m.group("attrs")):
            continue
        a = src[m.start("attrs"):m.end("attrs")]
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
    body = NONCODE.sub(lambda m: " " * len(m.group()) if m.group()[:2] in ("//", "/*") else m.group(), body)      # a setting named in a comment is not its default (2026-12-01: Strategy 90's header)
    for p in out:
        m = re.search(r"(?<![\w.])" + re.escape(p["name"]) + r"\s*=\s*" + STRDEF + r"\s*;", body) if p["type"] == "string" else None
        m = m or re.search(r"(?<![\w.])" + re.escape(p["name"]) + r"\s*=\s*([^;]+);", body)
        v = m.group(1).strip() if m else None
        if v is None:                                  # a property initializer: public int BbPeriod { get; set; } = 20;
            m = re.search(r"\b" + re.escape(p["name"]) + r"\s*\{\s*get;\s*set;\s*\}\s*=\s*([^;]+);", src)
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
            elif v[:1] == '"' or v[:2] == '@"':
                v = v.lstrip("@").strip('"')           # a string (it may hold dots and semicolons)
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
