# timeout=180
# DRILL COPY (drills/, 16 Dec 2026): 2026-11-28-optimization/a7/win/nt_exit.py with DEMO-number masking and a strict safe-dialog
# allowlist. Never clicks any dialog mentioning cancelling orders, closing/flattening positions, active strategies or disabling rows,
# and refuses any unrecognized dialog (exit 4) so the owner decides. No forced kill.
import re, sys, time

FORBIDDEN_RE = re.compile(
    r"cancel|close\s+position|close\s+all|flatten|liquidat|order|position|active\s+strateg|strateg(?:y|ies)|disable|account",
    re.IGNORECASE,
)
SAFE_EXIT_TEXTS = (
    "Any changes made to a default workspace(s) will be lost. Would you like to continue without saving?",
    "Are you sure you want to exit NinjaTrader?",
)


def mask(s):
    return re.sub(r"DEMO\d+", "DEMO", str(s))


def classify_dialog(title, texts, buttons):
    """Decide whether a NinjaTrader exit dialog may be answered automatically.
    Returns ('press', button_name) for an exact safe exit prompt with zero forbidden terms, or ('refuse', reason)."""
    joined = " ".join(str(t or "") for t in texts)
    full = (str(title or "") + " " + joined).strip()
    if FORBIDDEN_RE.search(full):
        return "refuse", "dialog mentions orders, positions, strategies or cancellation"
    body = " ".join(str(t or "").strip() for t in texts if str(t or "").strip())
    allowed = {
        ("Warning", SAFE_EXIT_TEXTS[0]),
        ("NinjaTrader", SAFE_EXIT_TEXTS[1]),
    }
    if (title, body) not in allowed:
        return "refuse", "unrecognized exit dialog"
    if sorted(buttons) not in (["No", "Yes"], ["Close", "No", "Yes"]):
        return "refuse", "unexpected exit buttons"
    return "press", "Yes"


ARMED = "__CONSENTED_RESTART__"


def main():
    if ARMED != "workspace-preserved":
        return 3
    sys.path.insert(0, r"C:\ats")
    import ntui
    pid = ntui.nt_pid()
    cc = ntui.control_center()
    cc.set_focus()
    time.sleep(0.5)
    before = {ntui.handle(x) for x in ntui.nt_windows(pid)}
    answered = False
    cc.close()
    for _ in range(20):
        time.sleep(1.5)
        wins = ntui.nt_windows(pid)
        if not wins:
            break
        new = [w for w in wins if ntui.handle(w) not in before]
        if not new:
            continue
        print("new dialogs:", len(new))
        if answered or len(new) != 1:
            return 4
        w = new[0]
        texts = [t.element_info.name or "" for t in w.descendants(control_type="Text")]
        buttons = list(w.descendants(control_type="Button"))
        action, detail = classify_dialog(w.window_text(), texts, [b.element_info.name for b in buttons])
        hit = [b for b in buttons if b.element_info.name == "Yes"]
        if action != "press" or len(hit) != 1 or not hit[0].is_enabled():
            print("REFUSED DIALOG: owner required")
            return 4
        answered = True
        hit[0].invoke()
        print("pressed Yes")
        before.add(ntui.handle(w))
    print("done")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        print("exit unresolved")
        sys.exit(4)
