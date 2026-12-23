#!/usr/bin/env bash
# Builds the browser version into an output folder. Usage: tools/web/build.sh <out> [dev]
# Release builds are ahead-of-time compiled (needs: dotnet workload install wasm-tools). "dev" is faster and has test hooks.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; OUT="$(mkdir -p "$1" && cd "$1" && pwd)"; TMP="$(mktemp -d)"
FLAGS=(-p:Aot=true); [ "${2:-}" = dev ] && FLAGS=(-p:DebugTools=true)
dotnet publish "$ROOT/src/BrasslightWeb/BrasslightWeb.csproj" -c Release "${FLAGS[@]}" -o "$TMP" | grep -E "error|warning CS|-> $TMP" || true
mv "$TMP/wwwroot/_framework" "$TMP/wwwroot/engine"  # some hosts reserve names that start with an underscore
cp -r "$TMP/wwwroot/." "$OUT/"
A="$ROOT/src/Brasslight/Assets"; mkdir -p "$OUT/assets/sprites" "$OUT/assets/audio" "$OUT/assets/loc"
cp "$A"/Art/Sprites/*.png "$A"/Art/Sprites/*.json "$OUT/assets/sprites/"
(cd "$A/Art/Audio" && find . \( -name '*.mp3' -o -name '*.json' \) -exec cp --parents {} "$OUT/assets/audio/" \;)
cp "$A"/StreamingAssets/loc/*.json "$OUT/assets/loc/"; cp "$A/StreamingAssets/balance.json" "$OUT/assets/"
du -sh "$OUT"
