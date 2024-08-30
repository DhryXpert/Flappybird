"""Logging configuration and graceful resource helpers."""

import logging

import pygame


def configure_logging(debug=False):
    """Configure application logger at DEBUG or INFO level."""
    level = logging.DEBUG if debug else logging.WARNING
    logging.basicConfig(
        level=level,
        format="[%(levelname)s] %(name)s: %(message)s",
    )
    return logging.getLogger("flappybird")


def load_font(name, size, bold=False):
    """Load system font with graceful fallback to Pygame's built-in font."""
    try:
        font = pygame.font.SysFont(name, size, bold=bold)
        if font is not None:
            return font
    except pygame.error:
        pass
    return pygame.font.Font(None, size)
