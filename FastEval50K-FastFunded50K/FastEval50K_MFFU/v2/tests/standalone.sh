#!/usr/bin/env bash
# Build the offline API first, then compile the production file as the only source.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet-sdk}"
build=$(mktemp -d "$PWD/.build.XXXXXXXX")
trap 'rm -rf -- "$build"' EXIT
export HOME="$build" DOTNET_CLI_HOME="$build" TMPDIR="$build" XDG_CACHE_HOME="$build"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export DOTNET_EnableDiagnostics=0 COMPlus_EnableDiagnostics=0
compiler=("$DOTNET_ROOT/dotnet" "$DOTNET_ROOT/sdk/8.0.428/Roslyn/bincore/csc.dll"
    -nologo -langversion:7.3 -warnaserror+ -deterministic+ -optimize+)
for ref in "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/8.0.34/ref/net8.0/*.dll; do
    compiler+=("-r:$ref")
done
"${compiler[@]}" -target:library -out:"$build/Services.dll" Stub.cs
compiler+=("-r:$build/Services.dll")
"${compiler[@]}" -target:library -out:"$build/Strategy.dll" ../FastEval50K_MFFU.cs
echo 'Standalone Roslyn C# 7.3 (offline stub, warnings as errors) passed with 0 errors, 0 warnings.'
sha256sum ../FastEval50K_MFFU.cs
