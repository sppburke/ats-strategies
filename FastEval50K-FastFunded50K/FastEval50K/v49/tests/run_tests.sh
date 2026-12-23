#!/usr/bin/env bash
# Offline only. Build standalone strategies and reference those exact DLLs from the drivers.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
root=$PWD
export DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet-sdk}"
build=$(mktemp -d "$root/impl_v47/tests/.build.XXXXXXXX")
fund=$(mktemp -d "$root/impl_ff8/tests/.build.XXXXXXXX")
trap 'rm -rf -- "$build" "$fund"' EXIT
export HOME="$build" DOTNET_CLI_HOME="$build" TMPDIR="$build" XDG_CACHE_HOME="$build"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export DOTNET_EnableDiagnostics=0 COMPlus_EnableDiagnostics=0 DOTNET_PROCESSOR_COUNT=3
compiler=("$DOTNET_ROOT/dotnet" "$DOTNET_ROOT/sdk/8.0.428/Roslyn/bincore/csc.dll"
          -nologo -langversion:7.3 -warnaserror+ -deterministic+ -optimize+)
for ref in "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/8.0.34/ref/net8.0/*.dll; do
    compiler+=("-r:$ref")
done
compile() {
    local label=$1 status=0
    shift
    "${compiler[@]}" "$@" || status=$?
    echo "Roslyn $label exit=$status"
    return "$status"
}
ev=impl_v47/FastEval50K.cs
ff=impl_ff8/FastFunded50K.cs
compile stubs -target:library -out:"$build/Services.dll" impl_mffu_eval_v1/tests/Stub.cs
compiler+=("-r:$build/Services.dll")
compile v49 -target:library -out:"$build/Eval.dll" "$ev"
compile ff10 -target:library -out:"$build/Funded.dll" "$ff"
compile joint -target:library -out:"$build/Joint.dll" "$ev" "$ff" \
    impl_mffu_eval_v1/FastEval50K_MFFU.cs impl_mffu_funded_v1/FastFunded50K_MFFU.cs
sha256sum "$ev" "$ff" impl_mffu_eval_v1/FastEval50K_MFFU.cs impl_mffu_funded_v1/FastFunded50K_MFFU.cs
if [[ ${1:-} == --build-only ]]; then exit 0; fi
# Compile the exact pre-release sources separately, against the same API as Joint.dll.
before="$root/backup_before_v49_1223"
compile previous -target:library -out:"$build/Previous.dll" "$before/$ev" "$before/$ff" \
    "$before/impl_mffu_eval_v1/FastEval50K_MFFU.cs" "$before/impl_mffu_funded_v1/FastFunded50K_MFFU.cs"
compile BarParity -target:exe -out:"$build/BarParity.dll" impl_v47/tests/BarParity.cs
compile original -target:library -out:"$build/Original.dll" impl_v46/FastEval50K.cs impl_ff7/FastFunded50K.cs
compile ChainRegression -target:exe -out:"$build/ChainRegression.dll" impl_v47/tests/ChainRegression.cs
compile EvalTests -target:exe -r:"$build/Eval.dll" -out:"$build/EvalTests.dll" \
    impl_v47/tests/{StrategyTests,TelemetryTests,DispatchTests,SpeedTests,CashTrailTests,EvalTests}.cs
compile FundedTests -target:exe -define:FUNDED -r:"$build/Funded.dll" -out:"$build/FundedTests.dll" \
    impl_v47/tests/{StrategyTests,TelemetryTests,DispatchTests,SpeedTests,CashTrailTests}.cs impl_ff8/tests/FundedTests.cs
run_suite() {
    local suite=$1 dir=$2 status=0 mode
    echo '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"8.0.0"}}}' > "$build/${suite}Tests.runtimeconfig.json"
    (cd "$dir" && "$DOTNET_ROOT/dotnet" exec --runtimeconfig "$build/${suite}Tests.runtimeconfig.json" \
        "$build/ChainRegression.dll" "$build/Original.dll" "$build/$suite.dll") || status=1
    (cd "$dir" && "$DOTNET_ROOT/dotnet" "$build/${suite}Tests.dll") || status=1
    # Fresh processes with full compilation, as on .NET Framework.
    for mode in ondemand prepared; do
        (cd "$dir" && DOTNET_TieredCompilation=0 "$DOTNET_ROOT/dotnet" "$build/${suite}Tests.dll" "$mode") || status=1
    done
    python3 -B -W error impl_v47/tests/check_startup.py "$dir/startup.log" "$suite" || status=1
    python3 -B -W error impl_v47/tests/check_fleet.py "$dir" "$suite" || status=1
    return "$status"
}
# The suites share only the compiled DLLs. Run both at once and print them in order.
status=0
run_suite Eval "$build" > "$build/Eval.out" 2>&1 & eval_job=$!
run_suite Funded "$fund" > "$fund/Funded.out" 2>&1 & fund_job=$!
wait "$eval_job" || status=1
cat "$build/Eval.out"
wait "$fund_job" || status=1
cat "$fund/Funded.out"
(cd "$build" && "$DOTNET_ROOT/dotnet" exec --runtimeconfig EvalTests.runtimeconfig.json \
    BarParity.dll "$build/Previous.dll" "$build/Joint.dll") || status=1
bash impl_v47/tests/run_lock_tests.sh "$build" || status=1
exit "$status"
