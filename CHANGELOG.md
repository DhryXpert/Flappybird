# Changelog

All notable improvements to **Flappybird** are documented in this file.

## [2.0.0] - Modular Arcade Overhaul

### Added
- **Modular Package Structure (`flappybird/`):** Clean separation of configuration, entities, background, particles, audio, storage, achievements, UI, autopilot, and CLI.
- **Difficulty Modes:** `Easy`, `Normal`, and `Hard` presets tuning gravity, flap strength, pipe gap, base speed, and speed scaling.
- **Visual Environment:** Scrolling ground floor, parallax city skyline and hills, `dt`-driven clouds, and dynamic Day → Sunset → Night sky cycle with stars and moon.
- **Game Feel & Effects:** 3D-shaded pipes, shaded/blinking bird sprite, feather puff & explosion particles, floating `+1`/`+2` score popups, impact flash, and screen shake.
- **Power-ups & Coins:** Spinning Gold Coins (`+2` pts), Shield (absorbs one collision), Slow-Mo, and Mini-Bird with HUD countdown bars and colorblind-distinct silhouettes.
- **Progression & UI:** Interactive Main Menu, Skin Shop (`Classic`, `Blue Jay`, `Crimson`, `Golden Eagle`, `Cyber Neon`), Settings menu, Stats & Medals screen, Pause menu with `3..2..1` countdown, and Achievement Toasts.
- **Modes & Accessibility:** Practice mode (`C`), Seeded runs (`--seed`), configurable flap keybindings, high-contrast outlines (`K`), and Lookahead AI Autopilot (`A` / `--autopilot`).
- **Audio Improvements:** Removed `numpy` dependency via stdlib PCM synthesis, added ADSR fade envelopes, milestone fanfares, mute toggle (`M`), and headless fallback.
- **Tooling & QA:** CLI flags (`--difficulty`, `--mute`, `--skin`, `--seed`, `--fps`, `--debug`, `--benchmark`), aspect-preserving resizable canvas, `pyproject.toml`, GitHub Actions CI, and 47 unit/integration tests.

### Fixed
- Applied `game_speed` multiplier to pipe scrolling and switched to distance-based pipe spawning.
- Added Left Mouse Button, `Up Arrow`, and `W` flap controls matching `README.md`.
- Synced bird hitbox padding and included pipe cap overhangs in collision checks.
- Converted physics and cloud animations to clamped delta-time (`dt`) so gameplay is frame-rate independent and pauses cleanly.

## [1.0.0] - Initial Single-File Release
- Core single-file Flappy Bird clone (`Flappybird.py`) and original prototype (`oldversion.py`).
