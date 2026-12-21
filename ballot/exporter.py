import csv
from pathlib import Path
from statistics import median

import cv2
import numpy as np

from ballot.models import Ballot, Square


class BallotExporter:
    def __init__(
        self,
        ballot: Ballot,
        directory: Path
    ):
        self.ballot = ballot
        self.directory = directory

        self.ballot_dir = self.directory / self.ballot.code
        self.raw_dir = self.ballot_dir / "raw"
        self.scaned_dir = self.ballot_dir / "scaned"

    def export(self) -> None:
        self.ballot_dir.mkdir()
        self.raw_dir.mkdir()
        self.scaned_dir.mkdir()

        self._export_photos()
        self._export_to_csv()
        self._export_to_txt()

    def _export_photos(self) -> None:
        for num, photo in enumerate(self.ballot.photos, start=1):
            raw_path = self.raw_dir / f"{num}.jpg"
            scaned_path = self.scaned_dir / f"{num}.jpg"

            self._save_image(raw_path, photo)
            self._save_image(
                scaned_path,
                self._draw_detected_squares(
                    photo, self.ballot.squares[num - 1]
                ),
            )

    def _export_to_csv(self) -> None:
        path = self.ballot_dir / "results.csv"
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(
                ["page_index", "square_index", "x", "y", "w", "h", "is_filled"]
            )

            for page_index, page_squares in enumerate(self.ballot.squares):
                for square_index, square in enumerate(page_squares):
                    x, y, w, h = square.coords
                    writer.writerow([
                        page_index,
                        square_index,
                        x,
                        y,
                        w,
                        h,
                        str(square.state),
                    ])

    def _export_to_txt(self) -> None:
        path = self.ballot_dir / "results.txt"
        lines: list[str] = []

        for page_squares in self.ballot.squares:
            for group in self._group_squares_by_row(page_squares):
                if len(group) != 3:
                    continue
                values = ("1" if square.state else "0" for square in group)
                lines.append(" ".join(values))

        content = "\n".join(lines) + ("\n" if lines else "")
        path.write_text(content, encoding="utf-8")

    @staticmethod
    def _center_y(square: Square) -> float:
        _, y, _, h = square.coords
        return y + h / 2

    @staticmethod
    def _center_x(square: Square) -> float:
        x, _, w, _ = square.coords
        return x + w / 2

    @staticmethod
    def _group_squares_by_row(
        squares: list[Square],
        y_tolerance: float | None = None,
    ) -> list[list[Square]]:
        if not squares:
            return []

        if y_tolerance is None:
            median_height = median(square.coords[3] for square in squares)
            y_tolerance = max(median_height * 0.8, 1.0)

        sorted_squares = sorted(squares, key=BallotExporter._center_y)
        groups: list[list[Square]] = []
        group_y_sums: list[float] = []

        for square in sorted_squares:
            cy = BallotExporter._center_y(square)
            if groups and abs(cy - group_y_sums[-1] / len(groups[-1])) <= y_tolerance:
                groups[-1].append(square)
                group_y_sums[-1] += cy
            else:
                groups.append([square])
                group_y_sums.append(cy)

        for group in groups:
            group.sort(key=BallotExporter._center_x)

        return groups

    def _save_image(
        self,
        filenpath: Path,
        image: np.ndarray
    ) -> None:
        _, encoded = cv2.imencode(".jpg", image)
        with filenpath.open("wb") as writer:
            writer.write(encoded)

    def _draw_detected_squares(
        self,
        image: np.ndarray,
        squareas: list[Square]
    ) -> np.ndarray:
        image_with_squares = image.copy()
        squareas.reverse()

        for square in squareas:
            x, y, w, h = square.coords
            color = (0, 255, 0) if square.state else (0, 0, 255)
            cv2.rectangle(image_with_squares, (x, y), (x + w, y + h), color, 2)

        return image_with_squares
