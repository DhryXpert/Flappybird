"""Flappy Bird arcade game package."""

from typing import Any

__version__ = "2.0.0"
__all__ = ["Game", "main", "__version__"]


def __getattr__(name: str) -> Any:
    if name in ("Game", "main"):
        from flappybird import game

        return getattr(game, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
