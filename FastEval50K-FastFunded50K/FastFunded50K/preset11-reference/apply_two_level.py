"""apply_two_level.py <in FastPass50K.cs> <out .cs>: add funded preset 11 (owner's choice 15 Dec 2026, "Two-level variant"):
preset 10 except that a trade risks 7.5% of the room while the floor is below its lock (FloorLock, +$100) and 10% once it is locked.
Reference: funded_two.chain_two (= funded.chain with that one line changed), install_1214/funded_chain_v11.csv / funded_payouts_v11.csv.
Every edit must find its anchor exactly once; nothing is written otherwise. Evaluation paths (Funded=false) are untouched."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8-sig').read()
bom = open(src, 'rb').read(3) == b'\xef\xbb\xbf'
E = [
 ("private double fShareS6, fShareOpen, fShareMid, fTargetMult, fRiskFrac, fDayCap, fDayLossCap, fReserve;",
  "private double fShareS6, fShareOpen, fShareMid, fTargetMult, fRiskFrac, fRiskFrac2, fDayCap, fDayLossCap, fReserve;"),
 ("if (Funded && FundedVersion != 0 && FundedVersion != 1 && FundedVersion != 5 && FundedVersion != 10)",
  "if (Funded && FundedVersion != 0 && FundedVersion != 1 && FundedVersion != 5 && FundedVersion != 10 && FundedVersion != 11)"),
 ('throw new ArgumentException("Unsupported funded preset. Use 0, 1, 5 or 10.");',
  'throw new ArgumentException("Unsupported funded preset. Use 0, 1, 5, 10 or 11.");'),
 ("if (FundedVersion >= 10) { fTargetMult = 2.0; fMicros = 0; fRiskFrac = 0.10; fMin1 = true; fDayCap = 300;",
  "if (FundedVersion >= 10) { fTargetMult = 2.0; fMicros = 0; fRiskFrac = FundedVersion == 11 ? 0.075 : 0.10; fMin1 = true; fDayCap = 300;"),
 ("else { fTargetMult = 0; fMicros = 1; fRiskFrac = 0; fMin1 = false; fDayCap = 600; fDayLossCap = 1; fReserve = 0; }\n",
  "else { fTargetMult = 0; fMicros = 1; fRiskFrac = 0; fMin1 = false; fDayCap = 600; fDayLossCap = 1; fReserve = 0; }\n"
  "            // Preset 11 (owner, 15 Dec 2026: two-level variant): 7.5% of the room until the floor locks at FloorLock, 10% after.\n"
  "            fRiskFrac2 = FundedVersion == 11 ? 0.10 : fRiskFrac;\n"),
 ("nn = Math.Min(MaxMicros, Math.Floor(fRiskFrac * room / (stPts * pv)));",
  "nn = Math.Min(MaxMicros, Math.Floor((floorRel >= FloorLock ? fRiskFrac2 : fRiskFrac) * room / (stPts * pv)));"),
 ('Description = "Supported funded presets: 10, 5, 1 or 0."',
  'Description = "Supported funded presets: 11 (two-level: 7.5% of the room until the floor locks, then 10%), 10, 5, 1 or 0."'),
]
for old, new in E:
    n = s.count(old)
    if n != 1:
        sys.exit("STOP: anchor found %d times: %s" % (n, old[:90]))
    s = s.replace(old, new)
open(dst, 'w', encoding='utf-8-sig' if bom else 'utf-8', newline='').write(s)
print("applied", len(E), "edits ->", dst)
