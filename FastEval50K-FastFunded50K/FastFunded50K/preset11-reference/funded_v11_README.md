# Funded preset 11: the two-level variant (owner's choice, 15 Dec 2026)

The chosen 10% version (preset 10) except the share of the room risked per trade: 7.5% while the floor is below its lock
(FloorLock = +$100, reached by a day close above $52,100), 10% once it is locked. Analysis: `funded_mix/DECISION.md` section 3
(`bot/funded_phase.py`): A $7,525 (dead 0%), B $5,718 (dead 7%) against preset 10's A $7,731 (dead 10.8%), B $6,339 (dead 5.3%).

- Reference: `bot/funded_two.py` `chain_two()` = `funded.chain()` with one line changed (risk share by `f >= 100`). Control: with
  rfrac2 = rfrac = 0.10 it reproduces `install_1214/funded_chain_v10.csv` and `funded_payouts_v10.csv` byte for byte (15 Dec 09:10).
  Preset 11 reference: `install_1214/funded_chain_v11.csv` (3,173 trades, one account, 45 payouts, $110,612) and
  `install_1214/funded_payouts_v11.csv`.
- Bot change: `apply_two_level.py <in.cs> <out.cs>` (7 anchored edits: field fRiskFrac2, validation and message, preset 11 in
  SetFundedPreset, the sizing line in FundedSize, the property description). Funded=false paths are untouched.
- Acceptance before any funded use: offline compile; Analyzer run `queue_fastpass_funded_v11.json` (BacktestChain, Funded,
  FundedVersion 11) compared with `python3 bot/compare_funded.py <bot chain csv> <bot payouts csv> v11`; review of the change.
