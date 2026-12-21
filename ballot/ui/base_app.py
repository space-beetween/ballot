import os

import numpy as np
import pygame

from .components.button import Button


class PygameBaseApp:
    def __init__(
        self,
        width_pct: float = 1.0,
        height_pct: float = 1.0,
        center: bool = False,
        title: str = ""
    ) -> None:
        if not pygame.get_init():
            pygame.init()

        if not pygame.display.get_init():
            pygame.display.init()

        if not pygame.font.get_init():
            pygame.font.init()

        display_info = pygame.display.Info()

        self.screen_width = int(display_info.current_w * width_pct)
        self.screen_height = int(display_info.current_h * height_pct)

        if center:
            center_x = (display_info.current_w - self.screen_width) // 2
            center_y = (display_info.current_h - self.screen_height) // 2

            os.environ["SDL_VIDEO_WINDOW_POS"] = f'{center_x},{center_y}'

        pygame.display.set_caption(title)

        self.screen = pygame.display.set_mode(
            (self.screen_width, self.screen_height)
        )

        self._buttons: dict[str, Button] = {}
        self._clock = pygame.time.Clock()
        self._fps = 60
        self._running = True

    def handle_event(self, event: pygame.event.Event) -> None:
        match event.type:
            case pygame.QUIT:
                self._running = False
            case pygame.MOUSEBUTTONDOWN:
                self.handle_click(event)

    def handle_click(self, click_event: pygame.event.Event) -> None:
        position = click_event.pos
        for button in self._buttons.values():
            if button.collidepoint(position):
                button.on_click()

    def update(self) -> None:
        pass

    def render(self) -> None:
        self.screen.fill((50, 50, 50))

        for button in self._buttons.values():
            self._draw_button(button)

    def run(self) -> None:
        while self._running:
            events = pygame.event.get()
            for event in events:
                self.handle_event(event)
            self.update()
            self.render()
            pygame.display.flip()
            self._clock.tick(self._fps)

        pygame.display.quit()

    def _register_button(self, name: str, button: Button) -> Button | None:
        if name in self._buttons:
            return
        self._buttons[name] = button
        return button

    def _calculate_item_position(
        self,
        from_width: float,
        from_height: float
    ) -> tuple[int, int]:
        return (
            int(self.screen_width * from_width),
            int(self.screen_height * from_height)
        )

    def _draw_button(self, button: Button) -> None:
        pygame.draw.rect(self.screen, button.background_color, button.rect)

        font = pygame.font.SysFont(None, 36)
        text_surface = font.render(button.text, True, button.foreground_color)
        text_rect = text_surface.get_rect(center=button.coords)
        self.screen.blit(text_surface, text_rect)

    def _draw_image(
        self,
        image: np.ndarray,
        coords: tuple[int, int] = (0, 0),
        size: tuple[int, int] | None = None
    ) -> None:
        native_size = (image.shape[1], image.shape[0])
        if size is None:
            size = native_size

        surface = pygame.image.frombuffer(image.tobytes(), native_size, 'RGB')

        if size is not None and size != native_size:
            surface = pygame.transform.scale(surface, size)
        self.screen.blit(surface, coords)
