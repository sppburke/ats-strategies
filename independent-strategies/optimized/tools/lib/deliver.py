"""Deliverable classes: write a set of settings into an Optimized class as its defaults.

patch_defaults(text, plist, settings, note) returns the class source with a labelled block appended at the end of its
State.SetDefaults branch (later assignments win in C#), so the values the class started from stay visible above it.
plist: the settings of the class as props.parse gives them (base class first), used for types.
defaults_of(sources) reads the effective defaults back: for every setting the LAST assignment in the class's
SetDefaults branch, else the base class's."""
import re

import props

SETDEF = re.compile(r"State\s*==\s*State\.SetDefaults\s*\)\s*\{")
MARK = "// ---- OPTIMIZED DEFAULTS"
PLAIN = ("int", "double", "bool")
_CLOCK = re.compile(r"\b(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\s*([AaPp][Mm]))?")
_SPAN = re.compile(r"TimeSpan\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)")
_ADD = re.compile(r"\.Add(Hours|Minutes|Seconds)\(\s*(\d+)\s*\)")
_BASES = ("DateTime.Today", "DateTime.MinValue")


def time_of_day(v):
    """'HH:MM:SS' of a date-and-time value. Read from a clock text ('08:30:00', '11/29/2026 08:30:00', '2:00 PM') or
    from the C# expression of a class default that starts from a date without a time (DateTime.Today or
    DateTime.MinValue) and adds one TimeSpan(h, m, s) or AddHours/AddMinutes/AddSeconds. None when it cannot be read
    with certainty (a fragment of an expression, anything else)."""
    s = str(v).strip()
    m = _CLOCK.search(s)
    if m and not s.startswith("DateTime"):
        h, mi, sec, ap = int(m.group(1)), int(m.group(2)), int(m.group(3) or 0), (m.group(4) or "").lower()
        if ap == "pm" and h < 12:
            h += 12
        if ap == "am" and h == 12:
            h = 0
        return f"{h:02d}:{mi:02d}:{sec:02d}" if h < 24 and mi < 60 and sec < 60 else None
    q = re.match(r'DateTime\.Parse\(\s*"(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AaPp][Mm])?)"', s)          # the class's default is a clock text
    if q:
        return time_of_day(q.group(1))
    base = next((b for b in _BASES if s.startswith(b)), None)
    if base is None:
        return None
    rest = s[len(base):]
    spans, adds = _SPAN.findall(rest), _ADD.findall(rest)
    left = _ADD.sub("", re.sub(r"\.Add\(\s*new\s+TimeSpan\([^)]*\)\s*\)", "", rest)).strip()
    if left or len(spans) > 1 or (spans and adds) or not (spans or adds):
        return None
    if spans:
        total = int(spans[0][0]) * 3600 + int(spans[0][1]) * 60 + int(spans[0][2])
    else:
        total = sum(int(n) * {"Hours": 3600, "Minutes": 60, "Seconds": 1}[k] for k, n in adds)
    if total >= 86400:
        return None
    return f"{total // 3600:02d}:{total % 3600 // 60:02d}:{total % 60:02d}"


def current_expr(body, name):
    """The right-hand side of the last assignment to a setting in a SetDefaults body; None when there is none."""
    hits = re.findall(r"(?<![\w.])" + re.escape(name) + r"\s*=\s*([^;]+);", body)
    return hits[-1].strip() if hits else None


def span(text):
    """(start, end) of the body of the State.SetDefaults branch: the text between its braces (braces are counted;
    none of these classes has a brace inside a string or comment of that branch)."""
    m = SETDEF.search(text)
    if not m:
        return None
    depth, i = 1, m.end()
    while i < len(text) and depth:
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        i += 1
    if depth:
        return None
    return m.end(), i - 1


def literal(p, v):
    t = p["type"]
    if t == "bool":
        if isinstance(v, str):
            v = v.strip().lower() == "true"
        return "true" if v else "false"
    if t == "int":
        if float(v) != int(float(v)):
            raise ValueError(f"{p['name']}: {v!r} is not a whole number")
        return str(int(float(v)))
    if t == "double":
        f = float(v)
        if f == int(f):
            return str(int(f))
        r = round(f, 10)
        return repr(r) if abs(r - f) <= 1e-13 * max(1.0, abs(f)) else repr(f)      # 16.000000000076 stays as it was tested (review b14: AutoStrategy55)
    return f"{t}.{v}"          # an enum


def patch_defaults(text, plist, settings, note, only_changed=False):
    """only_changed: write only the settings whose value differs from the class's current default (for classes with
    settings that have no plain literal, such as dates: those can then not be changed and need not be written)."""
    types = {p["name"]: p for p in plist}
    unknown = [k for k in settings if k not in types]
    if unknown:
        raise ValueError(f"not settings of the class: {unknown}")
    sp = span(text)
    if not sp:
        raise ValueError("no State.SetDefaults branch found")
    body = text[sp[0]:sp[1]]
    if MARK in body:                                   # replace an earlier block
        body = body[:body.index(MARK)]
    body = body.rstrip()
    last = [ln for ln in body.split("\n") if ln.strip()][-1]
    ind = last[:len(last) - len(last.lstrip())]
    closing = text[text.rfind("\n", 0, sp[1]) + 1:sp[1]]   # the indentation in front of the closing brace
    nl = "\r\n" if "\r\n" in text else "\n"
    names = [p["name"] for p in plist if p["name"] in settings]
    now = {k: (current_expr(body, k) if types[k]["type"] == "DateTime" else types[k]["default"]) for k in names}
    for k in names:           # a date-and-time setting must be readable on both sides, or the comparison means nothing
        if types[k]["type"] == "DateTime" and same(types[k], settings[k], now[k]) is None:
            raise ValueError(f"{k}: cannot compare the time of day of {settings[k]!r} with the class's default {now[k]!r}")
    if only_changed:
        names = [k for k in names if same(types[k], settings[k], now[k]) is False]
    for k in names:
        if types[k]["type"] == "string":
            raise ValueError(f"{k} ({types[k]['type']}) cannot be written as a default by this tool")
    lines = [f"{ind}{MARK} ({note}). The lines above are the values this class started from. ----"]
    row = []
    for k in names:
        if types[k]["type"] == "DateTime":      # same date base as the class's own default, so only the time of day changes
            h, mi, sec = (int(x) for x in time_of_day(settings[k]).split(":"))
            base = next((b for b in _BASES if str(now[k]).startswith(b)), "DateTime.MinValue")
            row.append(f"{k} = {base}.Add(new TimeSpan({h}, {mi}, {sec}));")
            continue
        row.append(f"{k} = {literal(types[k], settings[k])};")
        if sum(len(x) + 1 for x in row) > 100:
            lines.append(ind + " ".join(row))
            row = []
    if row:
        lines.append(ind + " ".join(row))
    return text[:sp[0]] + body + nl + nl.join(lines) + nl + closing + text[sp[1]:], names


def same(p, a, b):
    """Do two values of a setting mean the same? None when the type has no plain literal here."""
    if p["type"] == "bool":
        f = lambda v: v if isinstance(v, bool) else str(v).strip().lower() == "true"   # noqa: E731
        return f(a) == f(b)
    if p["type"] in ("int", "double"):
        if a is None or b is None:          # a default that stands in a field's initializer is not read here: written out explicitly (GROK3, 2026-12-01)
            return False
        try:
            return abs(float(a) - float(b)) < 1e-9
        except (TypeError, ValueError):     # a default assigned from a field (Strategy93: MaeStopThreshold = maeStopThreshold;): written out explicitly (2026-12-02)
            return False
    if p["type"] == "DateTime":       # the classes use the time of day only
        ta, tb = time_of_day(a), time_of_day(b)
        return None if ta is None or tb is None else ta == tb
    if p["type"] == "string":
        return None
    return str(a).split(".")[-1] == str(b).split(".")[-1]


def defaults_of(sources):
    """{setting: default} of a class given as [base file, ..., class file] (or one file)."""
    files = [sources] if isinstance(sources, str) else list(sources)
    out, plist = {}, []
    for f in files:
        for p in props.parse(f):
            plist.append(p)
            out[p["name"]] = p["default"]
    last = open(files[-1], encoding="utf-8-sig", errors="replace").read()
    sp = span(last)
    body = last[sp[0]:sp[1]] if sp else ""
    for p in plist:
        hits = re.findall(r"(?<![\w.])" + re.escape(p["name"]) + r"\s*=\s*([^;]+);", body)
        if not hits:
            continue
        v = hits[-1].strip()
        if p["type"] == "bool":
            v = v == "true"
        elif p["type"] == "int":
            v = int(v)
        elif p["type"] == "double":
            v = float(v.rstrip("dD"))
        elif p["type"] == "DateTime":
            pass                                  # the whole expression; time_of_day reads it
        else:
            v = v.split(".")[-1].strip('"')
        out[p["name"]] = v
    return out, plist
