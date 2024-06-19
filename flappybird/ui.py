"""Reusable UI button and keyboard-navigable menu components."""

import pygame

from flappybird.config import WHITE


class UIButton:
    """Clickable, hoverable, and keyboard-focusable rectangular button."""

    def __init__(
        self,
        rect,
        label,
        action=None,
        bg_color=(42, 62, 92),
        hover_color=(64, 102, 148),
        text_color=WHITE,
    ):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.hovered = False
        self.focused = False

    def contains(self, pos):
        return self.rect.collidepoint(pos)

    def update_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)
        return self.hovered

    def trigger(self):
        if callable(self.action):
            self.action()
            return True
        return False

    def draw(self, surface, font):
        active = self.hovered or self.focused
        color = self.hover_color if active else self.bg_color
        shadow_rect = self.rect.move(0, 3)
        pygame.draw.rect(surface, (18, 24, 34), shadow_rect, border_radius=10)
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        border = (255, 220, 80) if self.focused else (210, 225, 245)
        pygame.draw.rect(surface, border, self.rect, 2, border_radius=10)

        text_surf = font.render(self.label, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


class ButtonGroup:
    """Manages a vertical/grid list of UIButton instances with keyboard focus."""

    def __init__(self, buttons=None):
        self.buttons = list(buttons or [])
        self.focus_index = 0
        self._sync_focus()

    def _sync_focus(self):
        for idx, btn in enumerate(self.buttons):
            btn.focused = idx == self.focus_index

    def move_focus(self, delta):
        if not self.buttons:
            return
        self.focus_index = (self.focus_index + delta) % len(self.buttons)
        self._sync_focus()

    def handle_mouse_move(self, pos):
        for idx, btn in enumerate(self.buttons):
            if btn.update_hover(pos):
                self.focus_index = idx
                self._sync_focus()

    def handle_click(self, pos):
        for idx, btn in enumerate(self.buttons):
            if btn.contains(pos):
                self.focus_index = idx
                self._sync_focus()
                btn.trigger()
                return btn
        return None

    def activate_focused(self):
        if not self.buttons:
            return None
        btn = self.buttons[self.focus_index]
        btn.trigger()
        return btn

    def draw(self, surface, font):
        for btn in self.buttons:
            btn.draw(surface, font)
