# Flappybird

A modular, arcade-style Flappy Bird clone built in Python and `pygame-ce` with delta-time physics, dynamic day/night skies, power-ups, unlockable bird skins, medals, achievements, and an optional lookahead AI autopilot.

---

## Features

- **Frame-Rate Independent Physics:** Clamped delta-time (`dt`) physics, forgiving circular hitbox padding, and accurate pipe-cap collisions.
- **Difficulty Presets:** `Easy`, `Normal`, and `Hard` modes adjusting gravity, flap strength, pipe gap, speed, and progression curve.
- **Dynamic World & Effects:** Scrolling ground floor, parallax skyline & clouds, smooth Day → Sunset → Night sky cycle with twinkling stars and moon, 3D-shaded pipes, particle bursts, floating score popups, impact flash, and screen shake.
- **Coins & Power-ups:** Spinning Gold Coins (`+2` bonus points) plus **Shield** (absorbs one hit), **Slow-Mo**, and **Mini-Bird** pickups with colorblind-distinct shapes and HUD countdown bars.
- **Progression & UI:** Interactive mouse/keyboard menus, Skin Shop (`Classic Yellow`, `Blue Jay`, `Crimson`, `Golden Eagle`, `Cyber Neon`), Settings screen, Lifetime Stats & Medals (`Bronze`, `Silver`, `Gold`, `Platinum`), achievement toast notifications, and automatic migration from legacy `high_score.txt` to `save_data.json`.
- **Extra Modes & Tools:** Non-lethal Practice mode (`C`), deterministic seeded runs (`--seed`), Lookahead AI Autopilot (`A` / `--autopilot`), resizable aspect-preserving canvas, `F3` telemetry overlay, and pure-Python procedural audio (no `numpy` required).

---

## Requirements & Installation

- Python `3.10+`
- `pygame-ce>=2.4.0` (or compatible `pygame`)

```bash
pip install -r requirements.txt
```

Or install in editable mode:

```bash
pip install -e .
```

---

## Running the Game

```bash
python Flappybird.py
```

### CLI Options

```text
python Flappybird.py --difficulty hard --seed 2024
python Flappybird.py --autopilot --mute
python Flappybird.py --practice --fps 120
python Flappybird.py --benchmark 1200
```

Supported flags: `--difficulty {easy,normal,hard}`, `--mute`, `--skin {classic,bluejay,crimson,golden,cyber}`, `--seed SEED`, `--autopilot`, `--practice`, `--fps FPS`, `--debug`, `--benchmark [FRAMES]`, `--version`.

---

## Controls

- **Flap / Jump:** `Space`, `Up Arrow`, `W`, or `Left Mouse Button` (configurable in Settings)
- **Menu Navigation:** `Up` / `Down` arrows + `Enter` / `Space` or Mouse click
- **Pause / Resume:** `P` (with `3..2..1` unpause countdown)
- **Restart (Game Over):** `R` (`Space` returns to Menu)
- **Mute Audio:** `M`
- **Toggle Practice Mode:** `C` (Menu / Settings)
- **Toggle Autopilot:** `A` (Menu / Get Ready / Playing)
- **Debug Overlays:** `H` (Hitboxes), `K` (High-Contrast outlines), `F3` (FPS & entity telemetry)
- **Back / Quit:** `Esc`

---

## Project Structure

- `Flappybird.py` — Main launcher / CLI entrypoint
- `oldversion.py` — Original single-file prototype preserved for reference
- `flappybird/` — Modular game package (`config.py`, `entities.py`, `powerups.py`, `background.py`, `particles.py`, `audio.py`, `storage.py`, `achievements.py`, `ui.py`, `autopilot.py`, `cli.py`, `logging_utils.py`, `game.py`)
- `tests/` — Unit and headless integration test suite
- `.github/workflows/ci.yml` — Automated CI checks

---

## Running Tests

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m unittest discover -s tests -v
```

---

## License

Released under the [MIT License](LICENSE).
