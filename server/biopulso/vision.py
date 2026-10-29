"""Conservative sticky-card change measurement, never insect identification.

Coordinates refer to the original image. A fixed, textured frame and a neutral
control patch outside the card ROI are required to distinguish optical failures
from real added marks. See docs/trap-camera.md before using field alerts.
"""

from __future__ import annotations

import base64
import binascii
import struct
from typing import Any

import cv2
import numpy as np

MAX_IMAGE_BYTES = 2 * 1024 * 1024
MAX_PIXELS = 4_000_000
MAX_DIMENSION = 2048
ANALYSIS_MAX_DIMENSION = 800
ALGORITHM_VERSION = 1


def _dimensions(data: bytes) -> tuple[int, int]:
    """Read dimensions before decoding, limiting allocation from untrusted input."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        if len(data) < 33 or data[12:16] != b"IHDR":
            raise ValueError("PNG incompleto")
        return struct.unpack(">II", data[16:24])
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("Solo se admiten imágenes JPEG o PNG")
    offset = 2
    sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while offset < len(data):
        if data[offset] != 0xFF:
            raise ValueError("Cabecera JPEG inválida")
        while offset < len(data) and data[offset] == 0xFF:
            offset += 1
        if offset >= len(data):
            break
        marker = data[offset]
        offset += 1
        if marker in {0xD8, 0xD9, 0x01} or 0xD0 <= marker <= 0xD7:
            continue
        if marker == 0xDA or offset + 2 > len(data):
            break
        length = struct.unpack(">H", data[offset : offset + 2])[0]
        if length < 2 or offset + length > len(data):
            raise ValueError("Segmento JPEG incompleto")
        if marker in sof:
            if length < 8:
                raise ValueError("Dimensiones JPEG ausentes")
            height, width = struct.unpack(">HH", data[offset + 3 : offset + 7])
            return width, height
        offset += length
    raise ValueError("No se pudieron leer las dimensiones JPEG")


def decode_image(data: bytes) -> np.ndarray:
    if not isinstance(data, bytes) or not data or len(data) > MAX_IMAGE_BYTES:
        raise ValueError("La imagen debe contener entre 1 byte y 2 MiB")
    width, height = _dimensions(data)
    if min(width, height) < 64 or max(width, height) > MAX_DIMENSION or width * height > MAX_PIXELS:
        raise ValueError("Dimensiones de imagen fuera de límites")
    try:
        frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    except cv2.error as exc:
        raise ValueError("No se pudo decodificar la imagen") from exc
    if frame is None or frame.shape != (height, width, 3):
        raise ValueError("Imagen dañada o dimensiones inconsistentes")
    return frame


def _validate_frame(image: np.ndarray) -> None:
    if not isinstance(image, np.ndarray) or image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("Se requiere una imagen BGR uint8")
    height, width = image.shape[:2]
    if min(width, height) < 64 or max(width, height) > MAX_DIMENSION or width * height > MAX_PIXELS:
        raise ValueError("Dimensiones de imagen fuera de límites")


def _yellow(hsv: np.ndarray) -> np.ndarray:
    return cv2.inRange(hsv, np.array([15, 65, 60]), np.array([45, 255, 255])) > 0


def _work_image(image: np.ndarray) -> np.ndarray:
    scale = min(1.0, ANALYSIS_MAX_DIMENSION / max(image.shape[:2]))
    if scale == 1.0:
        return image.copy()
    return cv2.resize(image, (round(image.shape[1] * scale), round(image.shape[0] * scale)), interpolation=cv2.INTER_AREA)


def _roi_mask(shape: tuple[int, ...], roi: list[int]) -> np.ndarray:
    mask = np.zeros(shape[:2], dtype=np.uint8)
    x, y, width, height = roi
    mask[y : y + height, x : x + width] = 255
    return mask


def _control_masks(baseline: np.ndarray, roi: list[int]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    region = _roi_mask(baseline.shape, roi)
    # Exclude a margin around adhesive so new marks near its edges cannot become
    # registration evidence. Calibration requires fixed features outside this.
    control = cv2.bitwise_not(cv2.dilate(region, np.ones((41, 41), np.uint8)))
    hsv = cv2.cvtColor(baseline, cv2.COLOR_BGR2HSV)
    neutral = (control > 0) & (hsv[:, :, 1] < 45) & (hsv[:, :, 2] >= 50) & (hsv[:, :, 2] <= 245)
    return region > 0, control, neutral


def make_baseline(image: np.ndarray, roi: list[int]) -> dict[str, Any]:
    _validate_frame(image)
    if not isinstance(roi, list) or len(roi) != 4 or any(type(n) is not int for n in roi):
        raise ValueError("roi debe ser [x, y, ancho, alto] con enteros")
    x, y, width, height = roi
    ih, iw = image.shape[:2]
    if min(width, height) < 32 or x < 8 or y < 8 or x + width > iw - 8 or y + height > ih - 8:
        raise ValueError("La ROI debe estar dentro de la tarjeta y dejar marco visible")
    baseline = _work_image(image)
    scaled = [round(x * baseline.shape[1] / iw), round(y * baseline.shape[0] / ih),
              round(width * baseline.shape[1] / iw), round(height * baseline.shape[0] / ih)]
    region, control, neutral = _control_masks(baseline, scaled)
    hsv = cv2.cvtColor(baseline, cv2.COLOR_BGR2HSV)
    valid = region & _yellow(hsv)
    clean_fraction = float(valid.sum() / region.sum())
    if clean_fraction < 0.80:
        raise ValueError("La tarjeta de referencia debe tener al menos 80% de amarillo limpio en ROI")
    if float(np.median(hsv[:, :, 2][valid])) < 100:
        raise ValueError("La referencia está demasiado oscura")
    if neutral.sum() < 200:
        raise ValueError("Incluya una referencia gris o blanca mate fuera de la ROI")
    gray = cv2.cvtColor(baseline, cv2.COLOR_BGR2GRAY)
    points = cv2.goodFeaturesToTrack(gray, maxCorners=60, qualityLevel=0.02, minDistance=8, mask=control)
    if points is None or len(points) < 4:
        raise ValueError("Incluya al menos cuatro esquinas/marcas fijas visibles fuera de la ROI")
    encoded_ok, encoded = cv2.imencode(".png", baseline)
    if not encoded_ok or len(encoded) > MAX_IMAGE_BYTES:
        raise ValueError("La referencia no pudo guardarse dentro del límite")
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "original_shape": list(image.shape),
        "roi": roi.copy(),
        "analysis_roi": scaled,
        "baseline_png": base64.b64encode(encoded.tobytes()).decode("ascii"),
        "clean_fraction": round(clean_fraction, 5),
        "measurement": "visible_added_marks_not_insect_count",
    }


def _uncertain(reason: str, quality: dict[str, Any]) -> dict[str, Any]:
    return {"status": "uncertain", "coverage_pct": None, "reason": reason, "quality": quality}


def analyze_image(image: np.ndarray, calibration: dict[str, Any]) -> dict[str, Any]:
    _validate_frame(image)
    if not isinstance(calibration, dict) or calibration.get("algorithm_version") != ALGORITHM_VERSION:
        raise ValueError("Versión de calibración no compatible")
    quality: dict[str, Any] = {"algorithm_version": ALGORITHM_VERSION, "field_validated": False}
    if list(image.shape) != calibration.get("original_shape"):
        return _uncertain("frame_size_changed", quality)
    raw_png = calibration.get("baseline_png")
    if not isinstance(raw_png, str) or len(raw_png) > (MAX_IMAGE_BYTES * 4 // 3 + 8):
        raise ValueError("Referencia de calibración inválida")
    try:
        baseline = decode_image(base64.b64decode(raw_png, validate=True))
    except (ValueError, binascii.Error) as exc:
        raise ValueError("Referencia de calibración dañada") from exc
    roi = calibration.get("analysis_roi")
    if not isinstance(roi, list) or len(roi) != 4 or any(type(n) is not int for n in roi):
        raise ValueError("ROI de calibración inválida")
    x, y, rw, rh = roi
    if min(x, y) < 0 or min(rw, rh) < 1 or x + rw > baseline.shape[1] or y + rh > baseline.shape[0]:
        raise ValueError("ROI de calibración fuera de imagen")
    current = _work_image(image)
    if current.shape != baseline.shape:
        raise ValueError("Dimensiones internas de calibración inconsistentes")
    region, control, neutral = _control_masks(baseline, roi)
    if neutral.sum() < 200:
        raise ValueError("Referencia neutra insuficiente")
    before = cv2.cvtColor(baseline, cv2.COLOR_BGR2HSV)
    now = cv2.cvtColor(current, cv2.COLOR_BGR2HSV)
    valid = region & _yellow(before)
    if valid.sum() < 0.8 * region.sum():
        raise ValueError("Referencia amarilla insuficiente")
    reference_v = float(np.median(before[:, :, 2][neutral]))
    current_v = float(np.median(now[:, :, 2][neutral]))
    ratio = current_v / reference_v
    quality["illumination_ratio"] = round(ratio, 4)
    if not 0.70 <= ratio <= 1.40:
        return _uncertain("lighting_changed", quality)
    normalized = np.clip(current.astype(np.float32) / ratio, 0, 255).astype(np.uint8)
    gray_before = cv2.cvtColor(baseline, cv2.COLOR_BGR2GRAY)
    gray_now = cv2.cvtColor(normalized, cv2.COLOR_BGR2GRAY)
    points = cv2.goodFeaturesToTrack(gray_before, maxCorners=60, qualityLevel=0.02, minDistance=8, mask=control)
    if points is None or len(points) < 4:
        return _uncertain("registration_unavailable", quality)
    try:
        tracked, status, error = cv2.calcOpticalFlowPyrLK(gray_before, gray_now, points, None, winSize=(15, 15), maxLevel=2)
    except cv2.error:
        return _uncertain("registration_failed", quality)
    if tracked is None or status is None or error is None:
        return _uncertain("registration_failed", quality)
    good = (status.ravel() > 0) & (error.ravel() < 25)
    quality["tracked_markers"] = int(good.sum())
    if good.sum() < max(4, int(len(points) * 0.65)):
        return _uncertain("frame_obstructed_or_blurred", quality)
    displacement = np.linalg.norm(tracked[good, 0] - points[good, 0], axis=1)
    shift = float(np.percentile(displacement, 90))
    quality["marker_shift_px"] = round(shift, 3)
    if not np.isfinite(shift) or shift > 2.0:
        return _uncertain("camera_or_frame_moved", quality)
    edge_mask = cv2.dilate(cv2.Canny(gray_before, 50, 120), np.ones((3, 3), np.uint8)) > 0
    edge_mask &= control > 0
    if edge_mask.sum() < 50:
        return _uncertain("registration_unavailable", quality)
    edge_error = float(np.mean(cv2.absdiff(gray_before, gray_now)[edge_mask]))
    quality["frame_difference"] = round(edge_error, 3)
    if edge_error > 24:
        return _uncertain("frame_obstructed_or_blurred", quality)
    normalized_hsv = cv2.cvtColor(normalized, cv2.COLOR_BGR2HSV)
    yellow_remaining = _yellow(normalized_hsv) & valid
    remaining_fraction = float(yellow_remaining.sum() / valid.sum())
    quality["yellow_remaining_fraction"] = round(remaining_fraction, 4)
    if remaining_fraction < 0.25:
        return _uncertain("card_missing_or_heavily_obstructed", quality)
    hue_difference = np.abs(normalized_hsv[:, :, 0].astype(np.int16) - before[:, :, 0].astype(np.int16))
    if float(np.median(hue_difference[yellow_remaining])) > 6:
        return _uncertain("card_color_or_lighting_changed", quality)
    # Bright white glare over a large area is not interpreted as insect coverage.
    glare = valid & (now[:, :, 1] < 40) & (now[:, :, 2] > 245)
    quality["glare_fraction"] = round(float(glare.sum() / valid.sum()), 4)
    if quality["glare_fraction"] > 0.05:
        return _uncertain("glare_or_light_occlusion", quality)
    color_delta = np.max(cv2.absdiff(baseline, normalized), axis=2)
    darkened = normalized_hsv[:, :, 2].astype(np.float32) < before[:, :, 2].astype(np.float32) * 0.72
    altered = valid & ((~_yellow(normalized_hsv)) | darkened) & (color_delta > 35)
    # Count changed pixels directly; morphology would bias small-insect areas.
    coverage = float(altered.sum() / valid.sum() * 100)
    if coverage > 60:
        return _uncertain("high_coverage_needs_visual_inspection", quality)
    return {
        "status": "ok",
        "coverage_pct": round(coverage, 2),
        "reason": "visible_added_marks_not_insect_count",
        "quality": quality,
    }
