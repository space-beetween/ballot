import cv2
import numpy as np
import pytest

from ballot.image_processor import ImageProcessor


@pytest.fixture
def processor() -> ImageProcessor:
    return ImageProcessor()


@pytest.fixture
def image():
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    cv2.rectangle(img, (30, 30), (70, 70), (255, 255, 255), cv2.FILLED)
    return img


@pytest.fixture
def grid_image():
    pattern = np.array([[0, 255], [255, 0]], dtype=np.uint8)
    img = np.tile(pattern, (50, 50))
    return img


def test_finding_contours(processor: ImageProcessor, image: np.ndarray):
    result = processor.find_ballot_contour(image)
    expected = np.array([
        [30, 30],
        [70, 30],
        [70, 70],
        [30, 70]
    ])
    np.testing.assert_allclose(result, expected, atol=1)


@pytest.mark.parametrize("exp, factor", [
    ((10, 20, 40, 60), 0.0),
    ((20, 35, 20, 30), 0.5),
    ((30, 50, 0, 0), 1.0)
])
def test_shrink_rect(
    processor: ImageProcessor,
    exp: tuple[int, int, int, int],
    factor: float
):
    res = processor.shrink_rect(10, 20, 40, 60, shrink_factor=factor)
    assert res == exp
