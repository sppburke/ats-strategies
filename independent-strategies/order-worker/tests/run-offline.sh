#!/usr/bin/env bash
# Build the plain console suite with the supplied SDK and no package restore.
set -euo pipefail
cd "$(dirname "$0")/.."
export HOME="$PWD/.home" DOTNET_CLI_HOME="$PWD/.home" TMPDIR="$PWD/.home/tmp"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_EnableDiagnostics=0
mkdir -p "$TMPDIR"
out=$(mktemp -d "$TMPDIR/orderworker.XXXXXXXX")
trap 'rm -rf -- "$out"' EXIT
sdk=$(realpath "${ORDERWORKER_SDK:-../../dotnet}")
refs=()
for ref in "$sdk"/packs/Microsoft.NETCore.App.Ref/8.0.*/ref/net8.0/*.dll; do
    refs+=("-r:$ref")
done
"$sdk/dotnet" "$sdk/sdk/8.0.428/Roslyn/bincore/csc.dll" -nologo -noconfig -nostdlib+ \
    -warnaserror+ -langversion:7.3 -target:exe "-out:$out/Tests.dll" "${refs[@]}" \
    AtsOrderWorkerCore.cs AtsOrderWorkerVolume.cs tests/*.cs
cp tests/replay_fixture.csv "$out/"
echo '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"8.0.0"}}}' > "$out/Tests.runtimeconfig.json"
"$sdk/dotnet" "$out/Tests.dll"
