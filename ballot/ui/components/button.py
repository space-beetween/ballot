from typing import Callable

import pygame


class Button:
    def __init__(
        self,
        coords: tuple[int, int],
        size: tuple[int, int],
        text: str,
        on_click: Callable[[], None],
        background_color: tuple[int, int, int] = (255, 255, 255),
        foreground_color: tuple[int, int, int] = (0, 0, 0),
    ) -> None:
        self.coords = coords
        self.size = size
        self.text = text
        self.on_click = on_click
        self.background_color = background_color
        self.foreground_color = foreground_color

    @property
    def rect(self) -> pygame.Rect:
        x, y = self.coords
        width, height = self.size
        return pygame.Rect(x - width // 2, y - height // 2, width, height)

    def collidepoint(self, pos: tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)
