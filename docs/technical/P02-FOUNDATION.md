# P02 technical foundation
Version: 0.1.0-p02. Approved design: P01, 2026-12-30 22:27 Asia/Tashkent. This is a technical base, not playable production.

## Engine
Godot 4.8 stable (official 6b1d9928d), GL Compatibility, GDScript, Windows/Linux x86_64.
- Official archive: https://godotengine.org/download/archive/4.8-stable/
- Headless import, smoke and boot run locally. A headless run is not a graphics benchmark.
- Benchmark: Godot editor command `godot --path game res://scenes/benchmark.tscn` at 1280x720, 5 sec warmup then 30 sec sampling. Logs avg FPS, p95 frame time, adapter, renderer and viewport to user://benchmark-p02.json.
- Synthetic scene: 320 instanced spheres, moving camera; this tests the baseline only. Actual UHD 630/Iris Xe measurements and game-content benchmarks required, not claimed.
- Initial target: 30 FPS (p95 <= 33.3ms suggested), record drivers and actual settings.

## Git / review
Keep main as accepted baseline; future implementation branch `development/pXX-topic`, PR with task ID, exact commit SHA, tests, screenshots and owner approval. Do not merge if CI fails; public release never automatic. Branch protection is a plan until verified configured. GitHub native code and docs stay separate. Never commit build data, tokens, caches or server secrets.

## Asset pipeline
Review license and provenance before import; asset register, LOD, scale/naming and shared material budgets. See game/assets/README.md and ASSETS.csv. No sourced models imported yet.

## Input
WASD, Space, E, Escape; left stick, A, X, Start. Idempotent action registration. Real hardware and controller playtest pending.

## Server architecture (proposed, implementation P06)
Godot dedicated headless server with authority for match state; separate authentication, lobby, matchmaking, results and persistence modules. Client sends validated input intentions, receives snapshots; server owns progression and virtual state. Prototype in free local headless process first; no hosting purchased. Database schema and production provider to be selected after measured compute/bandwidth and cost. Single match instance, 10 slots, connection identity, reconnect token expiry, unique round ID; result writes idempotent. No public deployment in P02.
See https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_dedicated_servers.html

## Diagnostics / build
Build manifest records version, commit SHA, engine and stage. CI assembles manifest, smoke tests, PCK package and packed startup. Private artifact upload is opt-in because account storage quota was reached; upload is not treated as automatic test success or a release. Runtime prints version and SHA. Rollback: keep prior tested commit/artifact; don't overwrite or delete old release. Physical Windows/Linux test and rollback exercise still required. No public release.

## Physical test procedure
Windows: launch game/tools/run-p02-windows.cmd from the extracted source folder with official Godot 4.8 installed; run startup, 35-second FPS test and input probe. Keyboard W/A/S/D/Space/E/Esc; optionally controller left stick/A/X/Start. Save the two JSON reports. If no controller, report not tested rather than PASS. Linux: run the corresponding scenes directly with Godot 4.8. Acceptance is based on actual device evidence.
