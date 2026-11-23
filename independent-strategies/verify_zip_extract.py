#!/usr/bin/env python3
"""Read-only verification: compare ZIP member bytes with extracted source files.

Compares each member of a package's .zip against the corresponding file under the
package's src/ extraction (member names are normalized: some packages store Windows
backslash paths). Never writes into downloads/.

Usage: python3 verify_zip_extract.py
Exit code 0 = every member matched; 1 = at least one DIFFER/NO-EXT.
"""
import hashlib, os, sys, zipfile

BASE = "/mnt/data/ats-strategies"

def h(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()

def check(pkg_dir):
    zips = [os.path.join(r, f) for r, d, fs in os.walk(pkg_dir) for f in fs if f.endswith(".zip")]
    if not zips:
        print(f"  no zip in {os.path.relpath(pkg_dir, BASE)}")
        return 0, 0, 1
    zf = zipfile.ZipFile(zips[0])
    nmatch = ndiff = noext = 0
    for info in sorted(zf.infolist(), key=lambda i: i.filename):
        if info.filename.endswith("/"):
            continue
        member = info.filename            # original name, for reading from the zip
        norm = member.replace("\\", "/")  # normalized, for locating the extraction
        idx = norm.find("src/")
        ext = os.path.join(pkg_dir, norm[idx:]) if idx >= 0 else os.path.join(pkg_dir, "src", norm)
        in_zip = hashlib.sha256(zf.read(member)).hexdigest()
        if os.path.exists(ext):
            on_disk = h(ext)
            if on_disk == in_zip:
                nmatch += 1
            else:
                ndiff += 1
                print(f"  DIFFER {norm}")
        else:
            noext += 1
            print(f"  NO-EXT {norm}")
    print(f"  summary: {nmatch} match, {ndiff} differ, {noext} without extraction")
    return nmatch, ndiff, noext

PKGS = [
    "downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0",
    "downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB",
    "downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX",
    "downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ",
    "downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6",
    "downloads/gdrive/ats-strategy108zip__1eGTZACVW59XSDvpgfvsQkhwRVGmRBPmD",
]

total = (0, 0, 0)
for p in PKGS:
    print(f"== {p}")
    m, d, n = check(os.path.join(BASE, p))
    total = (total[0] + m, total[1] + d, total[2] + n)
print(f"TOTAL: {total[0]} match, {total[1]} differ, {total[2]} without extraction")
sys.exit(1 if (total[1] or total[2]) else 0)
