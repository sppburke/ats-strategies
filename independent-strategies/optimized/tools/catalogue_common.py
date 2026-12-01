"""What the two catalogue programs (catalogue_ats.py, catalogue_nb.py) share."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
for _p in (HERE, S + "/opt/lib", S + "/opt", S + "/opt/atsopt"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import assemble_nb as A   # noqa: E402
import mkreport           # noqa: E402

_money, _num = mkreport._money, mkreport._num
INSTR = ("NQ", "MNQ", "ES", "MES")
FIG_HEAD = ["| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |", "|---|---|---:|---:|---:|---:|---:|---:|"]


def when():
    return os.environ.get("ATS_WHEN") or os.popen("TZ=America/Chicago date '+%Y-%m-%d %H:%M'").read().strip()


def anchor(text):
    """GitHub's anchor of a heading."""
    a = re.sub(r"[^\w\- ]", "", text.strip().lower(), flags=re.U)
    return a.replace(" ", "-")


def link(path):
    return path.replace(" ", "%20")


def ev(rid):
    """The evaluation the README uses ('sel' costs), or None when the run is not here or none of its trades is priced."""
    if not mkreport.usable(rid) or mkreport.none_priced(rid):
        return None
    return mkreport.evaluate(rid)["sel"]


def fig_row(what, inst, rid):
    if mkreport.no_trades(rid):
        return f"| {what} | {inst} | 0: ran without a single trade | $0 | 0.00 | 0.00 | n/a | $0 |"
    if not mkreport.usable(rid):
        return f"| {what} | {inst} | not run | | | | | |"
    n = mkreport.none_priced(rid)
    if n:
        return f"| {what} | {inst} | n/a: the cost model could price none of its {n} trade{'s' if n != 1 else ''} | | | | | |"
    e = mkreport.evaluate(rid)["sel"]
    pf = e.get("pf")
    return (f"| {what} | {inst} | {e.get('priced_trades', e['trades']):,} | {_money(e['usd/day'])} | {_num(e['sharpe'])} | {_num(e['recent_sharpe'])} | "
            f"{_num(pf) if pf is not None else 'n/a'} | {_money(e['maxdd'])} |")


def size_line(run_of):
    """One line with the cost model's two sizes on the four instruments. run_of: instrument -> run id."""
    best, lim = [], []
    for i in INSTR:
        rid = run_of(i)
        if ev(rid) is None:
            best.append("n/a")
            lim.append("n/a")
            continue
        d = A.cap1(rid)
        best.append(f"{d['N_profit']} ({_money(d['usd/day at N_profit'])} a day)")
        lim.append(str(A._n(d["N participation"])))
    return ("- **Size in the cost model** (NQ / MNQ / ES / MES): contracts with the most net profit among the sizes searched " + " / ".join(best)
            + "; contracts within the model's participation limit " + " / ".join(lim) + ". Where the first is far above the second, the profit figure rests on "
            "orders larger than the model can vouch for.")


_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z*`\"])")


def verdict_short(text):
    """The first two sentences of a verdict and every later sentence that carries a bold statement."""
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    if not text:
        return ""
    parts = _SENT.split(text)
    keep = [p for k, p in enumerate(parts) if k < 2 or "**" in p]
    out = " ".join(keep)
    if out.count("**") % 2:                      # a bold statement that runs over a sentence break: take the whole text
        return text
    return out + (" (The section has the whole verdict.)" if len(keep) < len(parts) else "")


def short_status(s):
    """The first sentence of a status text; the second too when the first is only a label ("Partial.")."""
    s = re.sub(r"\s+", " ", s or "").strip()
    m = re.match(r"(.+?[.!?])(\s|$)", s)
    if not m:
        return s or "see the entry"
    first = m.group(1)
    if len(first) < 40:
        m2 = re.match(r"(.+?[.!?])(\s|$)", s[m.end():])
        if m2:
            first += " " + m2.group(1)
    return first


def plain(text):
    """Description text as Markdown shows it unchanged: a "<" that would open an HTML tag (as in "<Use instrument settings>")
    is written as an entity, or the renderer drops the words."""
    return re.sub(r"<(?=[A-Za-z/!?])", "&lt;", text)


def desc_block(d, fields=(("Entry rule", "entry_rule"), ("Exits", "exit_rules"), ("Filters and limits", "filters_and_limits"), ("Size", "sizing"),
                          ("Documented set-up", "documented_setup"), ("Needs", "dependencies"), ("Limits", "caveats"))):
    if not d:
        return ["*Description not written yet.*", ""]
    L = [plain(d["summary"].strip()), ""]
    for label, key in fields:
        v = (d.get(key) or "").strip()
        if v and v.lower().rstrip(".") not in ("not stated", "none"):
            L.append(f"- **{label}:** {plain(v)}")
    r = refs(d)
    if r:
        L.append(r)
    L.append("")
    return L


def refs(d):
    """The lines a description was written from and checked against, as the description file records them."""
    ev_ = [str(x).strip() for x in (d or {}).get("evidence") or [] if str(x).strip()]
    return ("- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): " + ", ".join(f"`{x}`" for x in ev_) + ".") if ev_ else ""


def section(text, heading):
    """The lines of the section of a README that starts with the given heading line (a prefix), to the next heading of the same or a higher level."""
    lines = text.split("\n")
    for k, ln in enumerate(lines):
        if ln.startswith(heading):
            level = len(ln) - len(ln.lstrip("#"))
            out = []
            for nxt in lines[k + 1:]:
                m = re.match(r"(#+) ", nxt)
                if m and len(m.group(1)) <= level:
                    break
                out.append(nxt)
            return out
    return []


def table_after(lines, marker):
    """The first table after the first line that starts with marker."""
    on, out = False, []
    for ln in lines:
        if not on:
            on = ln.startswith(marker)
            continue
        if ln.startswith("|"):
            out.append(ln)
        elif out:
            break
    return out


def paragraph(lines, marker):
    for ln in lines:
        if ln.startswith(marker):
            return ln
    return ""


def summary_rows(text):
    """The "In short" table of a README: (name, instrument) -> (reference cell, delivered cell)."""
    out = {}
    for ln in section(text, "## In short"):
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) >= 5 and c[2] in INSTR:
            out[(c[0], c[2])] = (c[3], c[4])
    return out


def _cellnum(cell):
    """('0.84', 71.0) from '0.84, $71'."""
    a, b = [x.strip() for x in cell.split(",", 1)]
    return a, float(b.replace("−", "-").replace("$", "").replace(",", ""))


def same_cell(a, b):
    """Two 'Sharpe, $ a day' cells say the same: the Sharpe text is equal and the dollars agree to the dollar."""
    try:
        (s1, m1), (s2, m2) = _cellnum(a), _cellnum(b)
    except Exception:
        return a == b
    return s1 == s2 and abs(m1 - m2) <= 0.51


def cell(rid):
    """'Sharpe, net $ a day' of a run, worded as the READMEs word it."""
    if mkreport.no_trades(rid):
        return "0.00, $0"
    if not mkreport.usable(rid):
        return "not run"
    n = mkreport.none_priced(rid)
    if n:
        return f"n/a (0 of {n} trade{'s' if n != 1 else ''} priced)"
    r = mkreport.evaluate(rid)["sel"]
    return f"{_num(r['sharpe'])}, {_money(r['usd/day'])}"
