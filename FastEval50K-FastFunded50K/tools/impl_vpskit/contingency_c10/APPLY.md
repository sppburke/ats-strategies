# C10 for Saturday 19 December

Keep the account name private. Choose once using the case-insensitive prefix question. Never enter the name in a command. Stop for a digits-only account or an actual local simulation or playback account.

| Starts with DEMO or Sim? | Bash selection | Effect |
|---|---|---|
| **NO** | `choice=case1` | Update the bundle verifier only. Refuse both prefixes and all digits. The other three files are identical to the reviewed copies. |
| **YES** | `choice=case2` | Update all four scripts. Refuse exact `Sim101`, exact `Playback101` and all digits. Permit other single stems subject to the reviewed checks. |

Case 1 accepts the playback name under the requested prefix rule. The choice of case does not establish which account is live.

## Apply one case locally

Run Bash from `bot/impl_vpskit/contingency_c10` on the build machine. First run the **one** selection assignment from the table. Then paste the entire block below. It starts from the reviewed tree and stops on a mismatch. Do not layer the cases or copy a four-entry manifest over the nine-entry bundle manifest.

The block updates the bundle and keeps the live-watch and hand-off sources in sync. For case 2 it also applies the two test-only diffs to those sources. It leaves the upstream verifier reference in `impl_livehost`, both strategies, the dispatcher and the bundle documents alone. These commands do not deploy to a VPS.

```bash
(
set -euo pipefail
bundle=../vps_bundle
watch=../../impl_livewatch/live_watch
handoff=../../impl_livehandoff
case "${choice:?Select case1 or case2 first}" in
  case1) final=a1ba921afb32be7dc37f2d5879493fef7c4dd251cd068b7fb8445888b28f8ebc ;;
  case2) final=a35a185c4939be1076499d634f0bf80ed2ab2764dbfb305a3cfcafdbc4a83ebb ;;
  *) exit 2 ;;
esac

# Check the reviewed bundle, the selected payload and the source counterparts.
echo "061b3f9bf777d4c47cb890772efa78d277913fa6880aeebda7134fc5c7a84604  $bundle/SHA256SUMS" | sha256sum --strict -c -
(cd "$bundle" && sha256sum --strict -c SHA256SUMS)
(cd "$choice" && sha256sum --strict -c SHA256SUMS)
cmp "$watch/live_state_read.ps1" "$bundle/live_state_read.ps1"
for f in manual_on_live.ps1 manual_release_live.ps1; do
  cmp "$handoff/$f" "$bundle/$f"
done
if [[ $choice == case2 ]]; then
  echo "77df2247fd8512e8a683abee3f123f1d1e4daeb549a37867b21204a3fe09f93e  $watch/tests/test_live_watch.py" | sha256sum --strict -c -
  echo "e82405da9c5753b4844b3166f4f80fb9963b59da0396ed4b7204f25c99c77d42  $handoff/test_handoff.ps1" | sha256sum --strict -c -
  patch --dry-run --forward --fuzz=0 -p1 -d "$watch/tests" < case2/tests/test_live_watch.py.diff
  patch --dry-run --forward --fuzz=0 -p1 -d "$handoff" < case2/tests/test_handoff.ps1.diff
fi

# Keep all nine entries in their original order. Check the new manifest before copying.
candidate=$(mktemp "$bundle/.SHA256SUMS.XXXXXXXX")
awk 'NR==FNR {line[$2]=$0; next} {print ($2 in line ? line[$2] : $0)}' \
  "$choice/SHA256SUMS" "$bundle/SHA256SUMS" > "$candidate"
echo "$final  $candidate" | sha256sum --strict -c -
cp "$choice/verify_live_install.ps1" "$bundle/"
if [[ $choice == case2 ]]; then
  cp case2/live_state_read.ps1 case2/manual_on_live.ps1 case2/manual_release_live.ps1 "$bundle/"
  cp case2/live_state_read.ps1 "$watch/"
  cp case2/manual_on_live.ps1 case2/manual_release_live.ps1 "$handoff/"
  patch --forward --fuzz=0 -p1 -d "$watch/tests" < case2/tests/test_live_watch.py.diff
  patch --forward --fuzz=0 -p1 -d "$handoff" < case2/tests/test_handoff.ps1.diff
fi
cmp "$watch/live_state_read.ps1" "$bundle/live_state_read.ps1"
for f in manual_on_live.ps1 manual_release_live.ps1; do
  cmp "$handoff/$f" "$bundle/$f"
done
chmod --reference="$bundle/SHA256SUMS" "$candidate"
mv "$candidate" "$bundle/SHA256SUMS"
(cd "$bundle" && sha256sum --strict -c SHA256SUMS)
echo "$final  $bundle/SHA256SUMS" | sha256sum --strict -c -
echo "C10 $choice verified"
)
```

Expect all nine bundle checks to read `OK` and the final line to confirm the selected case. If the block stops, hold the copy for review. The writes to multiple directories are separate operations.

## Output and manifest changes

Case 1 keeps the existing verifier lines, broadens `state_demo_stem_present` to the full prefix and adds `state_sim_stem_present`. The matching failures are `demo_stem_present` and `sim_stem_present`. Only this line changes in `vps_bundle/SHA256SUMS`.

```text
1afba1d010884ce1844d6df84360594584af34258e0df08b1173b291ce12e54b  verify_live_install.ps1
```

Case 2 replaces the verifier's demo flag and failure with `state_local_stem_present` and `local_stem_present` for either built-in. Where the Saturday notes expect the demo flag to read `no`, check the local flag for `no` instead. The reader keeps its v1 fields and reports either built-in via `forbidden.sim=True`. Both cases retain the numeric flag. These four lines change in case 2.

```text
87aeb85d584441facd5ca9754ce751e63e099febd83d713a3f51b5647b5f8f73  verify_live_install.ps1
1bfd1033390f2db6720fb4cb280cc07a075441b41a867452220d08a3ce2c5825  live_state_read.ps1
1330b0453aae607d228016ae145a9b33b0c9fff952a68ab2edd3183e6946135f  manual_on_live.ps1
13f7f0022309739405314b8047c385d5eb6aa7a7749d9515abaaa3f163544172  manual_release_live.ps1
```

## Reproduce before applying

From this directory, with the original source trees still in place, run the following offline commands. Use the reviewed baseline for each run. The suite runner patches only its own disposable copies. The extra `--reviewed` run for case 2 intentionally exposes the old prefix expectations and exits 1.

```bash
python3 -B tests/test_matrix.py
python3 -B tests/run_suites.py case1
python3 -B tests/run_suites.py case2
python3 -B tests/run_suites.py case2 --reviewed
```

Each case includes four script copies, one unified `.diff` per script against `../vps_bundle` and a four-line `SHA256SUMS` for those copies. Empty diffs mean byte-identical files. See [TEST_RESULTS.txt](TEST_RESULTS.txt) for coverage and original-suite results.
