# Contributing to Flappybird

Thank you for your interest in improving Flappybird!

## Project Layout

- `Flappybird.py` — Thin CLI entrypoint launching `flappybird.game.main()`.
- `flappybird/config.py` — Dimensions, physics constants, difficulty presets, bird skin palettes, and keybindings.
- `flappybird/entities.py` — `Bird`, `Pipe`, `Ground`, and `Coin` gameplay entities.
- `flappybird/powerups.py` — `PowerUp` and `PowerUpManager` (Shield, Slow-Mo, Mini-Bird).
- `flappybird/background.py` — `SkyCycle`, `CloudLayer`, and `ParallaxSkyline`.
- `flappybird/particles.py` — `ParticleSystem` and floating `ScorePopup` effects.
- `flappybird/audio.py` — Pure-Python PCM waveform synthesizer (`SoundManager`) with ADSR envelopes.
- `flappybird/storage.py` — JSON save system (`SaveStorage`) with legacy `high_score.txt` migration.
- `flappybird/achievements.py` — Medal tiers, achievement definitions, and slide-in toasts.
- `flappybird/ui.py` — `UIButton` and `ButtonGroup` menu navigation components.
- `flappybird/autopilot.py` — Lookahead ballistic AI (`AutopilotController`).
- `flappybird/cli.py` & `flappybird/logging_utils.py` — CLI argument parser and font/logging utilities.
- `tests/` — Automated unit and headless integration test suite.

## Development Setup

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## Running Tests & Benchmarks

Run the full test suite headlessly:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m unittest discover -s tests -v
```

Run a quick syntax check and headless Autopilot benchmark:

```bash
python -m compileall -q flappybird tests Flappybird.py
python Flappybird.py --benchmark 600
```

## Coding Conventions

- Keep physics and animations frame-rate independent using clamped `dt`.
- Keep changes covered by `unittest` tests in `tests/`.
- Preserve headless test compatibility (`SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`).
