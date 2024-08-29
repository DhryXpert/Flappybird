"""Flappy Bird entry point."""

import sys

from flappybird.game import Game, main

__all__ = ["Game", "main"]

if __name__ == "__main__":
    main(sys.argv[1:])
