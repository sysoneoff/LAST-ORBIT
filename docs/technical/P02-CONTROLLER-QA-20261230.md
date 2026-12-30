# P02 — Windows controller verification (2026-12-30 22:48 Asia/Tashkent)

Owner-supplied JSON reports and console log matched. Tested code c796977307dd284024bb78e44dd4c651388f764b; Godot 4.8 stable, Compatibility, UHD 630.

- Controller: all seven expected actions recorded: four directions, jump, interact, pause. **PASS**.
- Keyboard: prior physical test recorded all seven actions; empty keyboard array in this separate controller session is expected.
- Second synthetic 720p benchmark: 753.50 FPS mean, p95 1.39 ms, 22,607 samples. First benchmark 796 FPS. Not a promise of final game FPS.
- Windows P02 graphical and input checks passed. Linux physical test deferred by owner decision, not marked tested.

## Raw reports

### input-p02(1).json
```json
{
  "adapter": "Intel(R) UHD Graphics 630",
  "controller_actions": [
    "move_left",
    "move_forward",
    "move_back",
    "move_right",
    "jump",
    "interact",
    "pause_menu"
  ],
  "elapsed_ms": 47430,
  "engine": "4.8-stable (official)",
  "expected_actions": 7,
  "keyboard_actions": [],
  "os": "Windows"
}
```

### benchmark-p02(1).json
```json
{
  "adapter": "Intel(R) UHD Graphics 630",
  "avg_fps": 753.495951705525,
  "benchmark": "P02 synthetic 320 spheres",
  "engine": "4.8-stable (official)",
  "p95_ms": 1.38888888888889,
  "renderer": "gl_compatibility",
  "samples": 22607,
  "viewport": "(1280.0, 720.0)"
}
```
