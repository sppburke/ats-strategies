#!/usr/bin/env bash
# Gate A/B C# parity: check vendored sources, compile targets unmodified, then replay one if asked.
# Runs only inside the sandbox:
#   scripts/sandbox.sh --mode=build -- bash scripts/run_csharp_parity.sh --compile-only
#   scripts/sandbox.sh --mode=build -- bash scripts/run_csharp_parity.sh --run V3|V5|V45|V48|V9 <bars.bin> <out.csv> [driver options]
# --run exits with the driver's status: 0, or 1 when the replay or the funded settlement failed.
set -euo pipefail

usage() {
    echo "usage: run_csharp_parity.sh --compile-only | --run V3|V5|V45|V48|V9 <bars.bin> <out.csv> [driver options]" >&2
    exit 2
}
die() {
    echo "run_csharp_parity: $*" >&2
    exit 1
}

WS=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
STATE="${HARNESS_STATE:-$WS}"
PACK="$WS/packs/mnq_fast50k"
DRIVER_CS="$PACK/csharp/Driver.cs"
[[ -f "$DRIVER_CS" ]] || DRIVER_CS="$WS/csharp/Driver.cs"
VENDOR_DIR="$STATE/vendor"
[[ -d "$VENDOR_DIR" ]] || VENDOR_DIR="$WS/vendor"
build="$STATE/.build/csharp"

mode=${1:-}
case $mode in
    --compile-only)
        (( $# == 1 )) || usage
        ;;
    --run)
        (( $# >= 4 )) || usage
        target=$2
        [[ $target =~ ^V(3|5|45|48|9)$ ]] || usage
        bars=$(realpath -e -- "$3") || die "no bars file: $3"
        out=$(realpath -m -- "$4")
        [[ $out == "$WS"/* || $out == "$STATE"/* ]] || die "the output must be inside the workspace or HARNESS_STATE"
        shift 4
        ;;
    *)
        usage
        ;;
esac

# No build or replay without the read-only root. Outside the sandbox the parent directory is writable.
[[ ! -w $WS/.. ]] || die "run this through scripts/sandbox.sh --mode=build"

(cd "$VENDOR_DIR" && sha256sum -c --quiet MANIFEST.sha256) || die "vendor/ does not match MANIFEST.sha256"

export DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet-sdk}"
roslyn=$DOTNET_ROOT/sdk/8.0.428/Roslyn/bincore/csc.dll
refs=$DOTNET_ROOT/packs/Microsoft.NETCore.App.Ref/8.0.34/ref/net8.0
[[ -x $DOTNET_ROOT/dotnet && -f $roslyn && -f $refs/System.Runtime.dll ]] || die ".NET SDK 8.0.428 is not under DOTNET_ROOT"

# Build in a private directory, then rename into place: a parallel run never sees a half-written library.
mkdir -p "$build"
stage=$(mktemp -d "$build/stage.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
export HOME="$stage" DOTNET_CLI_HOME="$stage" TMPDIR="$stage" XDG_CACHE_HOME="$stage"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_EnableDiagnostics=0 COMPlus_EnableDiagnostics=0
export DOTNET_PROCESSOR_COUNT="${DOTNET_PROCESSOR_COUNT:-3}"

compiler=("$DOTNET_ROOT/dotnet" "$roslyn" -nologo -langversion:7.3 -warnaserror+ -deterministic+ -optimize+)
for ref in "$refs"/*.dll; do
    compiler+=("-r:$ref")
done
"${compiler[@]}" -target:library -out:"$stage/Services.dll" "$VENDOR_DIR/Stub.cs" || die "Stub.cs did not compile"

compile_target() {   # <target> <vendored strategy>
    "${compiler[@]}" -r:"$stage/Services.dll" -target:library -out:"$stage/$1.dll" "$VENDOR_DIR/$2" &&
    "${compiler[@]}" -r:"$stage/Services.dll" -r:"$stage/$1.dll" -target:exe -define:"$1" \
        -out:"$stage/Driver_$1.dll" "$DRIVER_CS" &&
    echo '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"8.0.0"}}}' \
        > "$stage/Driver_$1.runtimeconfig.json"
}

declare -A strategy=([V3]=FastPass50K_v3.cs [V5]=FastFunded50K_v5.cs [V45]=FastEval50K_v45_a7ref.cs [V48]=FastEval50K_v48.cs [V9]=FastFunded50K_v9.cs)
declare -A job
for t in V3 V5 V45 V48 V9; do
    compile_target "$t" "${strategy[$t]}" > "$stage/$t.log" 2>&1 &
    job[$t]=$!
done
failed=0
for t in V3 V5 V45 V48 V9; do
    if wait "${job[$t]}"; then
        echo "compiled $t"
    else
        failed=1
        echo "$t did not compile:" >&2
        sed "s|$DOTNET_ROOT|\$DOTNET_ROOT|g" "$stage/$t.log" >&2
    fi
done
(( failed == 0 )) || exit 1
for artifact in "$stage"/*.dll "$stage"/*.runtimeconfig.json; do
    mv -f -- "$artifact" "$build/"
done
[[ $mode == --run ]] || exit 0

mkdir -p -- "$(dirname -- "$out")"
"$DOTNET_ROOT/dotnet" "$build/Driver_$target.dll" "$bars" "$out" "$@"
