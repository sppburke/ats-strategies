"""Render one private emergency job locally. This module has no dispatch path."""
import hashlib
import os
from pathlib import Path
import re
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from baseline import read, require, validate_manual_ids

# Only adapt the reviewed sources. Never accept a caller-provided path or mode.
CANCEL = "order_cancel_any.py"
SOURCES = {
    CANCEL: "38721fd8f2b85ab136e65616f74f3385c6f6d1bcd353997376069be125581210",
    "pos_close_dryrun.py": "af60f07a6d41694547cd283e776bfc3216ddafdc4b74260c4f6e9efd775028df",
    "pos_close_close.py": "ba93814a3148ef30a516eec928efe20e4268b03117e9751fa1eeb63cabb7cda0",
}


def stage(root, tool, order_id):
    marker = root / "emergency"
    archive = root / "history.before.json"
    require(marker.is_file() and not marker.is_symlink() and archive.is_file() and not archive.is_symlink())
    ids = validate_manual_ids(read(archive)["manual_ids"])
    require(tool in SOURCES)
    source = (D.parent / "rehearsal_fe" / tool).read_bytes()
    require(hashlib.sha256(source).hexdigest() == SOURCES[tool])
    text = source.decode()

    # Share exactly the drill reader's field checks, including the fixed R101
    # order and the narrow Exit-only exception. Never infer IDs from a new view.
    reader = (D / "tabs_full_drill.py").read_text()
    start, end = "ACTIONS = ", "def account_view()"
    fields = reader[reader.index(start):reader.index(end)]
    require(fields.count("MANUAL_IDS = {}") == 1)
    fields = fields.replace("MANUAL_IDS = {}", "MANUAL_IDS = " + repr(ids))
    text = text[:text.index(start)] + fields + text[text.index(end):]
    if tool == CANCEL:
        require(re.fullmatch("[0-9]{6,20}", order_id) and order_id not in ids)
        text = text.replace("__ORDER_ID__", order_id)
        # Also recheck the exact contract in the selected row at the last
        # identity read. locate() already compares the intervening full terms.
        before = '        print("before:",'
        click = '            if (text_of(W(g.iface_grid.GetItem(hit[0][0], cols.index("ID")))) != ORDER_ID'
        require(text.count(before) == text.count(click) == 1)
        text = text.replace(before,
            '        if mine[0]["Instrument"] not in ("MNQ 03-27", "MNQ MAR27"):\n'
            '            raise Unresolved("unexpected contract; nothing requested")\n' + before)
        text = text.replace(click, click + '\n'
            '                    or text_of(W(g.iface_grid.GetItem(hit[0][0], cols.index("Instrument")))) != mine[0]["Instrument"]')
    else:
        require(order_id == "")
        # Remove obsolete authorization and confirmation instructions from the staged header.
        text = ("# timeout=240\n# Emergency DEMO only. A press leaves any dialog untouched (R104 7.10).\n"
                + text[text.index("MODE = "):])
        text = text.replace('or rows[0]["Side"] not in ("Long", "Short"):',
                            'or rows[0]["Side"] not in ("Long", "Short") or rows[0]["Quantity"] != "1":')
    compile(text, tool, "exec")
    with (root / tool).open("x") as out:
        out.write(text)


if __name__ == "__main__":
    os.umask(0o077)
    try:
        stage(Path(sys.argv[1]), *sys.argv[2:])
    except Exception:
        sys.exit("STOP. Emergency staging failed. Keep everything, report in the session and ask the owner.")
