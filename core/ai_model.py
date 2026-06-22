import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

from config import (
    MODEL_PATH, CLASS_NAMES, DEFAULT_IMG_SIZE,
    CONFIDENCE_THRESHOLD, NORMALIZE_INPUT, GRAYSCALE_INPUT,
    DISPLAY_NAMES,
)

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

_BOX_HIT  = (0, 220, 20)
_BOX_MISS = (0, 165, 255)
_TEXT_CLR = (0, 0, 0)


class AIModel:

    def __init__(self):
        self._model    = None
        self._img_size: tuple[int, int] = DEFAULT_IMG_SIZE
        self._load_model()

    def _load_model(self):
        try:
            import tensorflow as tf
            self._model = tf.keras.models.load_model(MODEL_PATH)
            shape = self._model.input_shape
            if shape[1] and shape[2]:
                self._img_size = (int(shape[1]), int(shape[2]))

        except ImportError:
            pass
        except Exception:
            pass

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def _preprocess(self, frame_bgr: np.ndarray) -> np.ndarray:
        h, w = self._img_size
        if GRAYSCALE_INPUT:
            gray    = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)
            resized = cv2.resize(gray, (w, h))
            arr     = np.expand_dims(resized, axis=-1)
        else:
            rgb     = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            resized = cv2.resize(rgb, (w, h))
            arr     = resized
        arr = np.expand_dims(arr, axis=0).astype("float32")
        if NORMALIZE_INPUT:
            arr /= 255.0
        return arr

    def predict(self, frame: np.ndarray) -> tuple[str | None, float]:
        if not self.is_loaded:
            return None, 0.0
        try:
            preds = self._model.predict(self._preprocess(frame), verbose=0)[0]

            idx        = int(np.argmax(preds))
            confidence = float(preds[idx])
            raw        = CLASS_NAMES[idx] if idx < len(CLASS_NAMES) else f"Class_{idx}"
            label      = DISPLAY_NAMES.get(raw, raw)

            if confidence >= CONFIDENCE_THRESHOLD:
                return label, confidence
            return None, confidence
        except Exception:
            return None, 0.0

    def detect_and_draw(
        self, frame_bgr: np.ndarray
    ) -> tuple[np.ndarray, list[tuple[str | None, float]]]:
        annotated   = frame_bgr.copy()
        label_list: list[tuple[str | None, float]] = []

        regions = self._find_bread_regions(frame_bgr)

        if not regions:
            label, conf = self.predict(frame_bgr)
            label_list.append((label, conf))
            self._draw_box_label(annotated, label, conf,
                                 0, 0, frame_bgr.shape[1], frame_bgr.shape[0])
            return annotated, label_list

        for (x1, y1, x2, y2) in regions:
            crop = frame_bgr[y1:y2, x1:x2]
            if crop.size == 0:
                continue
            label, conf = self._classify_crop(crop)
            label_list.append((label, conf))
            self._draw_box_label(annotated, label, conf, x1, y1, x2, y2)

        return annotated, label_list

    def _classify_crop(self, crop_bgr: np.ndarray) -> tuple[str | None, float]:
        try:
            preds      = self._model.predict(self._preprocess(crop_bgr), verbose=0)[0]
            idx        = int(np.argmax(preds))
            confidence = float(preds[idx])
            raw        = CLASS_NAMES[idx] if idx < len(CLASS_NAMES) else f"Class_{idx}"
            label      = DISPLAY_NAMES.get(raw, raw)

            if confidence >= CONFIDENCE_THRESHOLD:
                return label, confidence
            return None, confidence
        except Exception:
            return None, 0.0

    def _find_bread_regions(
        self, frame_bgr: np.ndarray
    ) -> list[tuple[int, int, int, int]]:
        h_img, w_img = frame_bgr.shape[:2]

        hsv   = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
        metal = cv2.inRange(hsv,
                            np.array([0,   0,  60], dtype=np.uint8),
                            np.array([180, 45, 255], dtype=np.uint8))
        fg = cv2.bitwise_not(metal)

        k_open  = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,  5))
        k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
        fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN,  k_open)
        fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, k_close)

        contours, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        pad        = 6
        border_mrg = 2
        min_area   = max(500, int(w_img * h_img * 0.008))
        max_area   = w_img * h_img * 0.60
        raw_regions = []

        for c in contours:
            area = cv2.contourArea(c)
            if not (min_area < area < max_area):
                continue
            x, y, bw, bh = cv2.boundingRect(c)
            if (x <= border_mrg or y <= border_mrg or
                    x + bw >= w_img - border_mrg or
                    y + bh >= h_img - border_mrg):
                continue
            fill_ratio = area / (bw * bh) if bw * bh > 0 else 0
            if fill_ratio < 0.25:
                continue
            ar = bw / bh if bh > 0 else 0
            if ar < 0.10 or ar > 10.0:
                continue
            x1 = max(0, x - pad)
            y1 = max(0, y - pad)
            x2 = min(w_img, x + bw + pad)
            y2 = min(h_img, y + bh + pad)
            raw_regions.append((x1, y1, x2, y2, area))

        raw_regions.sort(key=lambda r: r[4], reverse=True)
        regions: list[tuple[int, int, int, int]] = []
        for (x1, y1, x2, y2, _) in raw_regions:
            keep = True
            for (rx1, ry1, rx2, ry2) in regions:
                ix1 = max(x1, rx1)
                iy1 = max(y1, ry1)
                ix2 = min(x2, rx2)
                iy2 = min(y2, ry2)
                if ix2 > ix1 and iy2 > iy1:
                    inter    = (ix2 - ix1) * (iy2 - iy1)
                    area_cur = (x2 - x1) * (y2 - y1)
                    area_ref = (rx2 - rx1) * (ry2 - ry1)
                    if inter / min(area_cur, area_ref) > 0.30:
                        keep = False
                        break
            if keep:
                regions.append((x1, y1, x2, y2))

        if len(regions) < 2:
            regions = self._grid_regions(h_img, w_img)

        return regions




    def _grid_regions(
        self, h_img: int, w_img: int
    ) -> list[tuple[int, int, int, int]]:
        rows, cols = 3, 2
        cell_h = h_img // rows
        cell_w = w_img // cols
        regions = []
        for r in range(rows):
            for c in range(cols):
                x1 = c * cell_w
                y1 = r * cell_h
                x2 = min(w_img, x1 + cell_w)
                y2 = min(h_img, y1 + cell_h)
                regions.append((x1, y1, x2, y2))
        return regions

    def _draw_box_label(
        self, img: np.ndarray,
        label: str | None, confidence: float,
        x1: int, y1: int, x2: int, y2: int
    ):
        h_img, w_img = img.shape[:2]
        color  = _BOX_HIT if (label is not None) else _BOX_MISS
        thick  = max(2, int(min(w_img, h_img) / 250))

        cv2.rectangle(img, (x1, y1), (x2, y2), color, thick)

        name_str = label if label else "?"
        conf_str = f"{confidence:.0%}"
        text     = f"{name_str} ({conf_str})"

        font_size = max(16, int(min(w_img, h_img) / 30))
        try:
            pil_font = ImageFont.truetype("arial.ttf", font_size)
        except Exception:
            pil_font = ImageFont.load_default()

        pil_img  = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        draw     = ImageDraw.Draw(pil_img)

        bbox = draw.textbbox((0, 0), text, font=pil_font)
        tw   = bbox[2] - bbox[0]
        th   = bbox[3] - bbox[1]
        pad  = 4

        tx1 = x1
        ty1 = max(0, y1 - th - pad * 2)
        tx2 = tx1 + tw + pad * 2
        ty2 = ty1 + th + pad * 2
        if tx2 > w_img:
            tx1 = max(0, x2 - tw - pad * 2)
            tx2 = min(w_img, tx1 + tw + pad * 2)
        if ty1 < 0:
            ty1 = y1
            ty2 = ty1 + th + pad * 2

        r, g, b = color[2], color[1], color[0]
        draw.rectangle([tx1, ty1, tx2, ty2], fill=(r, g, b))
        draw.text((tx1 + pad, ty1 + pad), text, font=pil_font, fill=(0, 0, 0))

        result = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        img[:] = result
