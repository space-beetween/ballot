import cv2
import numpy as np
from imutils.perspective import four_point_transform

from ballot.config import Config
from ballot.models import Square

_conf = Config()


class ImageProcessor:
    def __init__(self) -> None:
        pass

    @staticmethod
    def find_ballot_contour(image: np.ndarray) -> np.ndarray:
        """
        Определяет контуры бюллетени на изображении

        Параметры
        ---------
        image: :class:`numpy.ndarray`
            Исходное изображение.

        Возвращаемое значение
        ---------------------

        :class:`np.ndarray`
            Контуры бюллетени
        """
        document_contour = np.array(
            [[0, 0],
             [image.shape[1], 0],
             [image.shape[1], image.shape[0]],
             [0, image.shape[0]]]
        )
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        _, threshold = cv2.threshold(
            blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )

        contours, _ = cv2.findContours(
            threshold, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE
        )
        contours = sorted(contours, key=cv2.contourArea, reverse=True)

        max_area = 0
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 1000:
                peri = cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, 0.015 * peri, True)
                if area > max_area and len(approx) >= 4:
                    x, y, w, h = cv2.boundingRect(contours[0])
                    document_contour = np.array(
                        [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
                    )
                    max_area = area
        return document_contour

    @staticmethod
    def find_ballot(image: np.ndarray) -> np.ndarray:
        """
        Определяет бюллетень на изображении

        Параметры
        ---------
        image: :class:`numpy.ndarray`
            Исходное изображение.

        Возвращаемое значение
        ---------------------

        :class:`np.ndarray`
            Найденный фрагмент с бюллетенью
        """
        contour = ImageProcessor.find_ballot_contour(image)
        warped = four_point_transform(image, contour.reshape(4, 2))

        return warped

    @staticmethod
    def get_background_stats(
        ballot_image: np.ndarray,
        size: int = 50
    ) -> tuple[float, float]:
        """
        Вычисляет среднее значение и среднее отклонение "фона" листа.
        Фоном листа считается область в левом верхнем углу листа,
        на котором нет никакой печати.

        Параметры
        ---------
        ballot_image: :class:`numpy.ndarray`
            Изображение бюллетени.
        size: :class:`int`
            Размер области для расчета значений.

        Вовзращаемое значение
        ---------------------

        :class:`tuple[float, float]`
            Среднее значение и среднее отклонение выбранной области
        """
        background = ballot_image[0:size, 0:size]
        mean = np.mean(background)
        std_dev = np.std(background)
        return mean, std_dev

    @staticmethod
    def shrink_rect(
        x, y, w, h, shrink_factor=0.5
    ) -> tuple[int, int, int, int]:
        """
        Сжимает область прямоугольника относительно центра
        на основе коэффициента `shrink_factor`

        Параметры
        ---------
        shrink_factor: :class:`float`
            Коэффициент сжатия

        Возвращаемое значение
        ---------------------
        :class:`tuple[int, int, int, int]`

        Параметры нового прямоугольника (x, y, w, h)
        """
        center_x, center_y = x + w // 2, y + h // 2
        new_w = int(w * (1 - shrink_factor))
        new_h = int(h * (1 - shrink_factor))
        new_x = center_x - new_w // 2
        new_y = center_y - new_h // 2
        return new_x, new_y, new_w, new_h

    @staticmethod
    def is_close(rect1, rect2, min_distance):
        """
        Проверяет, находятся ли центры двух квадратов на расстоянии
        меньше минимального. Используется для исключения дубликатов.
        """

        # центр первого квадрата
        x1, y1, w1, h1 = rect1
        center1_x = x1 + w1 / 2
        center1_y = y1 + h1 / 2

        # центр второго квадрата
        x2, y2, w2, h2 = rect2
        center2_x = x2 + w2 / 2
        center2_y = y2 + h2 / 2

        # расстояние между центрами
        distance = (center2_x - center1_x) ** 2 + (center2_y - center1_y) ** 2

        return distance < min_distance**2

    @staticmethod
    def is_square_filled(square: np.ndarray, threshold: float) -> bool:
        """
        Определяет, является ли граф заполненным

        Параметры
        ---------
        square: :class:`np.ndarray`
            ROI графа
        treshold: :class:`float`
            Порог заполнения в процентах

        Возвращаемое значение
        ---------------------

        :class:`bool`
            `True`, если доля черных пикселей выше порога, иначе `False`.
        """

        total = square.size
        if total == 0:
            return False

        black_pixels = np.sum(square == 0)
        fill_ratio = (black_pixels / total) * 100

        return fill_ratio > threshold

    @staticmethod
    def processing(image: np.ndarray) -> list[Square]:
        """
        Обработка изображения.
        Определяет заполненные и не заполненные графы

        Параметры
        ---------
        image: :class:`np.ndarray`
            Исходное изображение

        Возвращаемое значение
        ---------------------

        :class:`list[Square]`
            Список графов
        """

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.adaptiveThreshold(
            blurred,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            3,
            2,
        )
        kernel = np.ones((2, 2), np.uint8)
        closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(
            closed, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
        )

        squares = []
        for contour in contours:
            area = cv2.contourArea(contour)
            min_area = _conf.min_square_area
            max_area = _conf.max_square_area
            if max_area > area > min_area:
                arc_len = cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, 0.01 * arc_len, True)
                if len(approx) >= 4:
                    x, y, w, h = cv2.boundingRect(approx)
                    aspect_ratio = w / float(h)
                    aspect_threshold = _conf.aspect_ratio_threshold
                    if (
                        w > 10
                        and h > 10
                        and abs(aspect_ratio - 1) < aspect_threshold
                    ):
                        squares.append(((x, y, w, h), contour))

        filtered_squares = []
        for i, (rect1, contour1) in enumerate(squares):
            keep = True
            for j, (rect2, contour2) in enumerate(squares):
                is_close = ImageProcessor.is_close(
                    rect1, rect2, _conf.min_distance
                )
                if (
                    i != j
                    and is_close
                    and cv2.contourArea(contour2) > cv2.contourArea(contour1)
                ):
                    keep = False
                    break
            if keep:
                filtered_squares.append((rect1, contour1))

        squares_data = []
        for rect, _ in filtered_squares:
            x, y, w, h = rect
            d_x, d_y, d_w, d_h = ImageProcessor.shrink_rect(x, y, w, h)
            detected_square = thresh[d_y:d_y + d_h, d_x:d_x + d_w]

            if ImageProcessor.is_square_filled(
                detected_square, _conf.fill_threshold
            ):
                squares_data.append(Square(rect, True))
            else:
                squares_data.append(Square(rect, False))

        return squares_data
