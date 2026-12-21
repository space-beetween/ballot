import pygame

from ballot.models import Ballot, Square

from .base_app import PygameBaseApp
from .components.button import Button
from .components.colors import Colors


class BallotViewer(PygameBaseApp):
    def __init__(self, ballot: Ballot) -> None:
        super().__init__(
            width_pct=0.35,
            height_pct=0.80,
            title="Проверка результатов"
        )

        self.ballot = ballot
        self.next_button = self._register_button(
            "next_button",
            Button(
                coords=self._calculate_item_position(0.9, 0.95),
                size=(180, 40),
                background_color=Colors.SLATE.value,
                foreground_color=Colors.ASH.value,
                text="След.",
                on_click=self.next_page
            )
        )
        self.prev_button = self._register_button(
            "prev_button",
            Button(
                coords=self._calculate_item_position(0.1, 0.95),
                size=(180, 40),
                background_color=Colors.SLATE.value,
                foreground_color=Colors.ASH.value,
                text="Пред.",
                on_click=self.prev_page
            )
        )
        self.save_button = self._register_button(
            "save_button",
            Button(
                coords=self._calculate_item_position(0.5, 0.95),
                size=(180, 40),
                background_color=Colors.CHARCOAL.value,
                foreground_color=Colors.MIST.value,
                text="Сохранить",
                on_click=self.exit
            )
        )
        self.preview_size = (
            self.screen_width,
            self.screen_height * 0.9
        )

        self._index = 0

    def _change_page(self, offset: int) -> None:
        if not 0 <= self._index + offset < len(self.ballot):
            return
        self._index += offset

    def _draw_square(
        self,
        square: Square
    ) -> None:
        rect = pygame.Rect(self._get_scaled_coords(square.coords))
        color = (0, 255, 0) if square.state else (255, 0, 0)

        pygame.draw.rect(self.screen, color, rect, 2)

    def next_page(self) -> None:
        self._change_page(1)

    def prev_page(self) -> None:
        self._change_page(-1)

    def exit(self) -> None:
        self._running = False

    def handle_click(self, click_event):
        super().handle_click(click_event)
        for square in self.ballot.squares[self._index]:
            rect = pygame.Rect(self._get_scaled_coords(square.coords))
            if rect.collidepoint(click_event.pos):
                square.state = not square.state

    def update(self) -> None:
        super().update()

    def render(self) -> None:
        super().render()
        image = self.ballot.photos[self._index]
        self._draw_image(
            image,
            size=self.preview_size
        )
        for square in self.ballot.squares[self._index]:
            self._draw_square(square)

    def _get_scaled_coords(
        self,
        coords: tuple[int, int, int, int],
    ):
        scale_x, scale_y = self._get_image_scale()
        orig_x, orig_y, orig_w, orig_h = coords

        scaled_x = int(orig_x * scale_x)
        scaled_y = int(orig_y * scale_y)
        scaled_w = int(orig_w * scale_x)
        scaled_h = int(orig_h * scale_y)

        return scaled_x, scaled_y, scaled_w, scaled_h

    def _get_image_scale(self) -> tuple[float, float]:
        image = self.ballot.photos[self._index]
        scale_x = self.preview_size[0] / image.shape[1]
        scale_y = self.preview_size[1] / image.shape[0]

        return scale_x, scale_y
