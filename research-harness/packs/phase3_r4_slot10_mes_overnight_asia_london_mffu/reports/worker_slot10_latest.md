The pack is built and passes its tests, but I'd hold off on reserving it. The windows start an hour after the paper's evidence, and the study can only detect edges far larger than the paper reports. All 19 tests pass, no market data was read, and nothing was written to the ledger or registries.

**Decide before reserving**
1. **The windows look like Eastern times used as Central.** The paper's drift hour is 2:00–3:00 ET, which is 01:00–02:00 CT; your Europe window opens at 02:00 CT. Its significant Asian hour ends at 20:00 CT, just as your Asia window opens. I kept your times.
2. **The published effect is too small to detect.** After a typical sell-off it implies about 0 ticks in the Asia window and 2–3 in Europe. At the paper's own hours it is about 8 ticks, and the study needs about 20. I expect `KEEP` with either timing.
3. **This may not count as study 1.** The playbook treats another instrument as a new study of the same idea, and this drift was already tested on MNQ. As study 2 the threshold is 0.0167; the 20-tick result below still holds there.

**Synthetic power at `B=2000`**

| Edge per window | Reached `CHANGE` |
|---|---:|
| None | 0 of 9 |
| 3 ticks (about the published size) | 0 of 8 |
| 8 ticks ("slow") | 0 of 4 |
| 12 ticks | 0 of 4 |
| 16 ticks | 1 of 12 |
| 20 ticks | 13 of 16 (95% interval 57–93%) |
| 24 ticks | 2 of 2 |

- **Your 50% bar:** it is met at 20 ticks but not at 12–16. `half_edge` is the gate that fails.
- **Small samples:** the sandbox's 30-minute limit kept these counts low. Zero false positives in 9 runs still allows a true rate of up to 30%.
- **Two arms or 2×2:** they tied, 2 of 4 each on the same seeds, so I kept two arms.
- **Stops:** I set them at 0.4 of the overnight range, chosen on synthetic bars. At a 20-tick edge the `half_edge` shift is about 21% of the stop, just over your 20% limit.
- **End-to-end replay:** the unmodified `run_prop_study` matched my power scorer byte for byte.

The July 2026 Liberty Street update isn't in the library, so I couldn't check it. Even a `CHANGE` could not be acted on, because of the partial second feed and incomplete news history.

**Your call:** should I move both windows an hour earlier before you reserve? It's a small edit to `strategy.py`, plus rerunning the tests and power study. If you change them after reserving, the corrected version becomes study 2.

If you do reserve, pass `--delta-min 900 --max-ruin 0.05 --max-outlay 4500`, because the launcher's defaults differ. I also added `power_study.py` and two result files in `reports/` so the table can be reproduced. Start with `HYPOTHESIS.md`; it opens with these decisions.
