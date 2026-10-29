import struct

import cv2
import numpy as np
import pytest

from biopulso.vision import analyze_image, decode_image, make_baseline, MAX_IMAGE_BYTES


ROI = [100, 80, 200, 200]


def card_image():
    """Known synthetic 200x200 yellow adhesive inside a fixed grey frame."""
    image = np.full((360, 420, 3), 170, dtype=np.uint8)
    image[70:290, 90:310] = (0, 220, 220)
    for x, y in [(40, 35), (345, 35), (40, 310), (345, 310)]:
        image[y : y + 20, x : x + 20] = 20
        image[y + 5 : y + 15, x + 5 : x + 15] = 225
    return image


def encode(image, extension=".jpg"):
    ok, data = cv2.imencode(extension, image)
    assert ok
    return data.tobytes()


@pytest.mark.parametrize("percent", [0, 10, 30])
def test_known_coverage(percent):
    baseline = card_image()
    image = baseline.copy()
    image[80:280, 100 : 100 + 2 * percent] = 15
    result = analyze_image(image, make_baseline(baseline, ROI))
    assert result["status"] == "ok", result
    assert result["coverage_pct"] == pytest.approx(percent, abs=0.2)


def test_excludes_preexisting_print_from_denominator():
    baseline = card_image()
    baseline[90:110, 110:130] = 10
    calibration = make_baseline(baseline, ROI)
    assert analyze_image(baseline, calibration)["coverage_pct"] == 0
    image = baseline.copy()
    image[180:200, 210:230] = 10
    assert analyze_image(image, calibration)["coverage_pct"] == pytest.approx(400 / 39600 * 100, abs=0.02)


def test_small_exposure_change_is_normalized():
    baseline = card_image()
    image = np.clip(baseline.astype(float) * 0.85, 0, 255).astype(np.uint8)
    result = analyze_image(image, make_baseline(baseline, ROI))
    assert result["status"] == "ok", result
    assert result["coverage_pct"] == 0


@pytest.mark.parametrize("change,reason", [
    (lambda im: (im.astype(float) * 0.3).astype(np.uint8), "lighting_changed"),
    (lambda im: np.zeros_like(im), "lighting_changed"),
    (lambda im: cv2.warpAffine(im, np.float32([[1, 0, 8], [0, 1, 5]]), (420, 360), borderValue=(170, 170, 170)), "camera_or_frame_moved"),
    (lambda im: np.full_like(im, 170), "frame_obstructed_or_blurred"),
    (lambda im: cv2.GaussianBlur(im, (31, 31), 0), "frame_obstructed_or_blurred"),
])
def test_invalid_optics_do_not_claim_coverage(change, reason):
    baseline = card_image()
    result = analyze_image(change(baseline), make_baseline(baseline, ROI))
    assert result["status"] == "uncertain", result
    assert result["coverage_pct"] is None
    assert result["reason"] == reason, result


def test_missing_card_keeps_frame_but_is_uncertain():
    baseline = card_image()
    image = baseline.copy()
    image[70:290, 90:310] = 170
    result = analyze_image(image, make_baseline(baseline, ROI))
    assert result["status"] == "uncertain"
    assert result["coverage_pct"] is None


def test_frame_dimensions_changed():
    baseline = card_image()
    result = analyze_image(cv2.resize(baseline, (210, 180)), make_baseline(baseline, ROI))
    assert result["reason"] == "frame_size_changed"
    assert result["coverage_pct"] is None


def test_glare_rejected():
    baseline = card_image()
    image = baseline.copy()
    image[100:180, 120:180] = 255
    result = analyze_image(image, make_baseline(baseline, ROI))
    assert result["reason"] == "glare_or_light_occlusion", result
    assert result["coverage_pct"] is None


@pytest.mark.parametrize("roi", [[-1, 80, 200, 200], [100, 80, 1000, 200], [100, 80, 0, 200], [100, 80, True, 200], [100, 80, 200.0, 200]])
def test_reject_bad_roi(roi):
    with pytest.raises(ValueError):
        make_baseline(card_image(), roi)


def test_reject_baseline_without_yellow():
    image = card_image()
    image[80:280, 100:300] = 80
    with pytest.raises(ValueError, match="amarillo"):
        make_baseline(image, ROI)


def test_reject_baseline_without_reference_markers():
    image = np.full((360, 420, 3), (0, 220, 220), np.uint8)
    with pytest.raises(ValueError):
        make_baseline(image, ROI)


@pytest.mark.parametrize("extension", [".png", ".jpg"])
def test_bounded_decode(extension):
    image = card_image()
    decoded = decode_image(encode(image, extension))
    assert decoded.shape == image.shape


def test_oversized_dimensions_rejected_before_decode():
    fake_png = b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", 50000, 50000) + b"\x08\x02\0\0\0" + b"\0" * 4
    with pytest.raises(ValueError, match="Dimensiones"):
        decode_image(fake_png)


@pytest.mark.parametrize("data", [b"", b"not an image", b"\xff\xd8\xff", b"a" * (MAX_IMAGE_BYTES + 1)])
def test_reject_invalid_image(data):
    with pytest.raises(ValueError):
        decode_image(data)


def test_reject_corrupted_calibration():
    calibration = make_baseline(card_image(), ROI)
    calibration["baseline_png"] = "invalid!"
    with pytest.raises(ValueError, match="dañada"):
        analyze_image(card_image(), calibration)


def test_jpeg_noise_does_not_create_large_coverage():
    baseline = decode_image(encode(card_image()))
    result = analyze_image(decode_image(encode(card_image())), make_baseline(baseline, ROI))
    assert result["status"] == "ok", result
    assert result["coverage_pct"] < 0.5
