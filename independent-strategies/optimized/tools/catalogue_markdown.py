"""Markdown helpers shared by the ATS catalogue generators."""

import re


def anchor(text):
    """GitHub's anchor of a heading."""
    a = re.sub(r"[^\w\- ]", "", text.strip().lower(), flags=re.U)
    return a.replace(" ", "-")


def link(path):
    return path.replace(" ", "%20")


def plain(text):
    """Description text as Markdown shows it unchanged: a "<" that would open an HTML tag (as in "<Use instrument settings>")
    is written as an entity, or the renderer drops the words."""
    return re.sub(r"<(?=[A-Za-z/!?])", "&lt;", text)


def desc_block(d, fields=(("Entry rule", "entry_rule"), ("Exits", "exit_rules"), ("Filters and limits", "filters_and_limits"), ("Size", "sizing"),
                          ("Documented set-up", "documented_setup"), ("Needs", "dependencies"), ("Limits", "caveats")),
               *, evidence_label=None):
    if not d:
        return ["*Description not written yet.*", ""]
    L = [plain(d["summary"].strip()), ""]
    for label, key in fields:
        v = (d.get(key) or "").strip()
        if v and v.lower().rstrip(".") not in ("not stated", "none"):
            L.append(f"- **{label}:** {plain(v)}")
    r = refs(d, label=evidence_label)
    if r:
        L.append(r)
    L.append("")
    return L


def refs(d, *, label=None):
    """The lines a description was written from and checked against, as the description file records them."""
    ev_ = [str(x).strip() for x in (d or {}).get("evidence") or [] if str(x).strip()]
    heading = label or "**Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30):"
    return f"- {heading} " + ", ".join(f"`{x}`" for x in ev_) + "." if ev_ else ""
