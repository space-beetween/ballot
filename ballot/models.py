import itertools
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np


@dataclass
class Ballot:
    code: str = ""
    photos: list[np.ndarray] = field(default_factory=list)
    squares: list[list["Square"]] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.photos)

    def reset(self) -> None:
        self.code = ""
        self.photos = []
        self.squares = []


@dataclass
class Square:
    coords: tuple[int, int, int, int]
    state: bool
