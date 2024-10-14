"""Command-line argument parsing for Flappy Bird."""

import argparse
from typing import Optional, Sequence

from flappybird import __version__
from flappybird.config import BIRD_SKINS, DIFFICULTIES, FPS


def build_parser() -> argparse.ArgumentParser:
    """Create and return the CLI ArgumentParser."""
    parser = argparse.ArgumentParser(
        prog="Flappybird",
        description="Flappy Bird arcade game with skins, power-ups, achievements, and autopilot.",
    )
    parser.add_argument(
        "--difficulty",
        choices=sorted(DIFFICULTIES.keys()),
        default=None,
        help="Start with a specific difficulty preset.",
    )
    parser.add_argument(
        "--mute",
        action="store_true",
        help="Launch with all game audio muted.",
    )
    parser.add_argument(
        "--skin",
        choices=sorted(BIRD_SKINS.keys()),
        default=None,
        help="Preview or apply an unlocked bird skin on startup.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Use a deterministic integer seed for pipe and item generation.",
    )
    parser.add_argument(
        "--autopilot",
        action="store_true",
        help="Enable lookahead AI autopilot on startup.",
    )
    parser.add_argument(
        "--practice",
        action="store_true",
        help="Start in non-lethal Practice mode.",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=FPS,
        help="Target frame-rate cap (default: 60).",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable verbose debug logging.",
    )
    parser.add_argument(
        "--benchmark",
        type=int,
        nargs="?",
        const=1200,
        default=None,
        metavar="FRAMES",
        help="Run headless Autopilot simulation for N frames and print throughput stats.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """Parse CLI arguments from argv (or sys.argv when None)."""
    return build_parser().parse_args(argv)
