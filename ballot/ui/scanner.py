import time

import cv2

from ballot.config import Config
from ballot.image_processor import ImageProcessor
from ballot.models import Ballot

from .components.keys import Keys

_conf = Config()


class BallotScanner:
    def __init__(
        self,
        camera_index: int | None = None
    ) -> None:
        if camera_index is None:
            camera_index = _conf.camera_index

        self._camera = cv2.VideoCapture(camera_index)
        self._camera.set(cv2.CAP_PROP_FRAME_WIDTH, _conf.width)
        self._camera.set(cv2.CAP_PROP_FRAME_HEIGHT, _conf.height)
        self._camera.set(cv2.CAP_PROP_FOCUS, 0)

        self._current_frame = None  # late
        self._last_capture_at = 0
        self._is_scanning = False
        self._image_processor = ImageProcessor()

        self.ballot = Ballot()

    def _handle_key(self, key: int) -> None:
        match key:
            case Keys.ESCAPE | Keys.FINISH:
                self._is_scanning = False
            case Keys.SAVE:
                self._capture()

    def reset(self) -> None:
        self.ballot.reset()

    def _capture(self) -> None:
        if time.time() - self._last_capture_at < 1:
            return

        ballot_frame = self._image_processor.find_ballot(self._current_frame)
        ballot_frame = cv2.cvtColor(ballot_frame, cv2.COLOR_BGR2RGB)
        sqaures = self._image_processor.processing(ballot_frame)
        self.ballot.squares.append(sqaures)
        self.ballot.photos.append(ballot_frame)

        self._last_capture_at = time.time()

    def run(self, ballot_code: str) -> Ballot:
        self._is_scanning = True

        self.ballot.code = ballot_code

        while self._is_scanning:
            self._current_frame = self._camera.read()

            preview = cv2.resize(
                self._current_frame,
                (_conf.preview_width, _conf.preview_height),
            )
            cv2.imshow(ballot_code, preview)

            pressed_key = cv2.waitKeyEx(1)
            self._handle_key(pressed_key)

        cv2.destroyWindow(ballot_code)

        return self.ballot
