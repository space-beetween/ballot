from pathlib import Path
import csv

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

    def _export_photos(self) -> None:
        for num, photo in enumerate(self.ballot.photos, start=1):
            raw_path = self.raw_dir / f"{num}.jpg"
            scaned_path = self.scaned_dir / f"{num}.jpg"

            self._save_image(raw_path, photo)
            self._save_image(
                scaned_path,
                self._draw_detected_squares(photo, self.ballot.squares[num - 1])
            )

    def _export_to_csv(self) -> None:
        path = self.ballot_dir / "results.csv"
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(["page_index", "square_index", "x", "y", "w", "h", "is_filled"])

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
