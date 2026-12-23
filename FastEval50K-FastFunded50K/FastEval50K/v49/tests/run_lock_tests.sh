#!/usr/bin/env bash
# SPD-072, offline. Use the same NT8 API and production DLLs as the dispatch fixtures.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."
export DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet-sdk}"
build=$(mktemp -d /tmp/lock-tests.XXXXXXXX)
trap 'rm -rf -- "$build"' EXIT
export HOME="$build" DOTNET_CLI_HOME="$build" TMPDIR="$build" XDG_CACHE_HOME="$build"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export DOTNET_EnableDiagnostics=0 COMPlus_EnableDiagnostics=0 DOTNET_PROCESSOR_COUNT=3
dotnet="$DOTNET_ROOT/dotnet"
compiler=("$dotnet" "$DOTNET_ROOT/sdk/8.0.428/Roslyn/bincore/csc.dll"
          -nologo -langversion:7.3 -warnaserror+ -deterministic+ -optimize+)
for ref in "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/8.0.34/ref/net8.0/*.dll; do
    compiler+=("-r:$ref")
done
if [[ $# == 1 ]]; then
    cp -- "$1"/{Services,Joint}.dll "$build/"
else
    "${compiler[@]}" -target:library -out:"$build/Services.dll" impl_mffu_eval_v1/tests/Stub.cs
    "${compiler[@]}" -target:library -r:"$build/Services.dll" -out:"$build/Joint.dll" \
        impl_v47/FastEval50K.cs impl_ff8/FastFunded50K.cs \
        impl_mffu_eval_v1/FastEval50K_MFFU.cs impl_mffu_funded_v1/FastFunded50K_MFFU.cs
fi
compiler+=("-r:$build/Services.dll" "-r:$build/Joint.dll")
for suite in EVAL FUNDED MFFU_EVAL MFFU_FUNDED; do
    "${compiler[@]}" -target:exe -define:"$suite" -out:"$build/$suite.dll" \
        impl_v47/tests/{DispatchTests,SpeedTests,CashTrailTests,LockTests}.cs
done
cd -- "$build"
# Respect actual affinity, including in the child of the main test runner.
unset DOTNET_PROCESSOR_COUNT
export DOTNET_TieredCompilation=0
echo '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"8.0.0"}}}' > runtimeconfig.json
# Prefer CPU 0. A container's cpuset may start at a different CPU.
cpu=$(python3 -B -c 'import os; print(min(os.sched_getaffinity(0)))')
for suite in EVAL FUNDED MFFU_EVAL MFFU_FUNDED; do
    "$dotnet" exec --runtimeconfig runtimeconfig.json "$suite.dll" multi
    taskset -c "$cpu" "$dotnet" exec --runtimeconfig runtimeconfig.json "$suite.dll" single
done
