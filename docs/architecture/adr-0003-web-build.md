# ADR-0003: A second front end — the shared C# core compiled to WebAssembly

## Status
Accepted (as playable preview and test build). Using it as the *shipping* build is **Proposed** and needs the owner's decision.

## Date
2026-12-23

## Context

The game rules live in `Vamp.Core`, which has no Unity dependency. Unity cannot run in the authoring environment, so
nobody had ever seen or played the game. We need a version that can be played, tested end to end and shown to testers now.

## Decision

- `src/BrasslightWeb` compiles the **same** `Vamp.Core` sources to WebAssembly (.NET 8, AOT) and renders with Three.js.
- One bridge (`Program.cs`) advances the simulation and packs a frame into a pinned float buffer that JavaScript reads
  without copying. JavaScript contains no game rules.
- Art, score, texts and `balance.json` are read from `src/Brasslight/Assets`, so both front ends share every asset.
- `platform/desktop` (Electron), `platform/android` and `platform/ios` (Capacitor) wrap the web build into Windows, Linux,
  macOS, Android and iOS apps. All are fully offline. `.github/workflows/web-build.yml` builds and start-checks them on every push.

## Alternatives Considered

- **Wait for the Unity project**: keeps one front end but leaves the game unplayable until the owner sets up Unity.
- **Unity Web build**: needs the Unity editor and a licence as well.

## Consequences

- Positive: playable today, real end-to-end tests in CI, no engine licence needed for this path.
- Negative: two presentation layers to keep in step; every new visual feature must be added twice.
- Negative: desktop packages carry a browser engine (download well above 100 MB); a WebView depends on the phone's version.

### Choosing the shipping build (owner)

| | Unity build | Packaged web build |
|---|---|---|
| State | Code compiles against stubs, never run | Runs and is tested in CI |
| Steam achievements / cloud | Implemented (untested) | Not implemented; needs a native Steam module in the desktop shell |
| iOS | Unity Xcode export | Capacitor project generator; CI builds and starts it in the simulator |
| Performance headroom on weak phones | Better expected | Unmeasured on real devices |
| Extra work | Project creation, first-run fixes | Steam module, store signing, device tests |

Recommendation: play-test with the web build now. Decide after measuring it on a mid-range phone and a Steam Deck.

## ADR Dependencies
Builds on ADR-0001 (engine-independent core) and ADR-0002 (look). Does not supersede either.

## Engine Compatibility
No Unity API is used. .NET 8 with the `wasm-tools` workload; Three.js r170 (vendored); WebGL 2 required.

## GDD Requirements Addressed
`design/gdd/game-concept.md` (platforms, look), `design/gdd/horde-and-progression.md` (identical rules on all front ends).
