"""Logging configuration and graceful resource helpers."""

import logging

import pygame


def configure_logging(debug: bool = False) -> logging.Logger:
    """Configure application logger at DEBUG or WARNING level."""
    level = logging.DEBUG if debug else logging.WARNING
    logging.basicConfig(
        level=level,
        format="[%(levelname)s] %(name)s: %(message)s",
    )
    return logging.getLogger("flappybird")


def load_font(name: str, size: int, bold: bool = False) -> pygame.font.Font:
    """Load system font with graceful fallback to Pygame's built-in font."""
    try:
        font = pygame.font.SysFont(name, size, bold=bold)
        if font is not None:
            return font
    except pygame.error:
        pass
    return pygame.font.Font(None, size)
