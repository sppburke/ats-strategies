#!/usr/bin/env bash
# Offline NT8 API simulation. Keep the compiler, runtime and fixtures inside tests.
set -euo pipefail
tests_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
source_file="$tests_dir/../FastFunded50K_MFFU.cs"
export DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet-sdk}"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export DOTNET_EnableDiagnostics=0 COMPlus_EnableDiagnostics=0
build_dir="$(mktemp -d "$tests_dir/.roslyn.XXXXXXXX")"
trap 'rm -rf -- "$build_dir"' EXIT
cd "$build_dir"
export HOME="$PWD" DOTNET_CLI_HOME="$PWD" TMPDIR="$PWD" XDG_CACHE_HOME="$PWD"
compiler=("$DOTNET_ROOT/dotnet" "$DOTNET_ROOT/sdk/8.0.428/Roslyn/bincore/csc.dll"
          -nologo -langversion:7.3 -warnaserror+ -deterministic+ -optimize+)
for ref in "$DOTNET_ROOT"/packs/Microsoft.NETCore.App.Ref/8.0.34/ref/net8.0/*.dll; do
    printf '%s\n' "-r:\"$ref\""
done > refs.rsp
"${compiler[@]}" @refs.rsp -target:library -out:Services.dll "$tests_dir/Stub.cs"
"${compiler[@]}" @refs.rsp -target:library -out:Strategy.dll -r:Services.dll "$source_file"
echo 'PASS standalone strategy against offline NT8 stub (C# 7.3, warnings as errors, 0 errors, 0 warnings)'
