"""Skin tone and undertone analysis pipeline using OpenCV, MediaPipe, NumPy, and scikit-learn."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from sklearn.cluster import KMeans

try:
    import mediapipe as mp
except Exception:  # pragma: no cover - graceful import guard
    mp = None  # type: ignore[assignment]


# MediaPipe Face Mesh landmark indices for forehead, left cheek, and right cheek
_FOREHEAD_LANDMARKS = [10, 67, 109, 338, 297, 151, 9]
_LEFT_CHEEK_LANDMARKS = [116, 117, 118, 101, 50, 123, 187, 205]
_RIGHT_CHEEK_LANDMARKS = [345, 346, 347, 330, 280, 352, 411, 425]


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    r, g, b = (max(0, min(255, int(c))) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def _bgr_to_cie_lab(bgr_pixel: tuple[int, int, int]) -> tuple[float, float, float]:
    """Convert a single BGR 0..255 pixel to standard CIELAB (L* 0..100, a*, b* -128..127)."""
    patch = np.uint8([[list(bgr_pixel)]])
    lab = cv2.cvtColor(patch, cv2.COLOR_BGR2LAB)[0, 0]
    l_val = float(lab[0]) * (100.0 / 255.0)
    a_val = float(lab[1]) - 128.0
    b_val = float(lab[2]) - 128.0
    return l_val, a_val, b_val


def _classify_depth(l_star: float, b_star: float) -> tuple[str, float]:
    """Classify skin depth via Individual Typology Angle (ITA degrees)."""
    denom = b_star if abs(b_star) > 1e-3 else 1e-3
    ita = math.degrees(math.atan2(l_star - 50.0, denom))
    if ita > 55.0:
        label = "Fair"
    elif ita > 41.0:
        label = "Light"
    elif ita > 28.0:
        label = "Medium"
    elif ita > 10.0:
        label = "Tan"
    else:
        label = "Deep"
    return label, round(ita, 1)


def _classify_undertone(a_star: float, b_star: float) -> str:
    """Estimate Warm, Cool, or Neutral undertone from CIELAB a* (red) and b* (yellow)."""
    warmth_index = b_star - a_star
    hue_deg = math.degrees(math.atan2(b_star, max(a_star, 0.5)))

    if warmth_index >= 6.5 or hue_deg >= 60.0:
        return "Warm"
    if warmth_index <= 2.2 or hue_deg <= 48.0:
        return "Cool"
    return "Neutral"


def _assess_lighting(bgr_img: np.ndarray, face_box: tuple[int, int, int, int] | None) -> tuple[str, str]:
    """Check brightness and colour cast on the image/face to provide a candid lighting note."""
    roi = bgr_img
    if face_box is not None:
        x, y, w, h = face_box
        roi = bgr_img[max(0, y):y + h, max(0, x):x + w]
        if roi.size == 0:
            roi = bgr_img

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    mean_v = float(np.mean(hsv[:, :, 2]))
    clipped_pct = float(np.mean(hsv[:, :, 2] >= 248))

    b_mean, g_mean, r_mean = [float(np.mean(roi[:, :, i])) for i in range(3)]
    channel_avg = max((r_mean + g_mean + b_mean) / 3.0, 1.0)
    warm_cast = (r_mean - b_mean) / channel_avg

    if mean_v < 65:
        return "Low", "The photo looks quite dimly lit, so treat this shade as a gentle starting point."
    if clipped_pct > 0.22 or mean_v > 228:
        return "Moderate", "Strong highlights or bright exposure detected; softer natural daylight may shift the estimate."
    if abs(warm_cast) > 0.42:
        cast_dir = "warm/golden" if warm_cast > 0 else "cool/blue"
        return "Moderate", f"Noticeable {cast_dir} ambient lighting detected—your undertone estimate may lean that way."
    return "Good", "Balanced lighting detected across the sampled face regions."


def _extract_skin_bgr_from_roi(roi_bgr: np.ndarray) -> tuple[int, int, int] | None:
    """Filter skin pixels in an ROI and compute the dominant skin BGR via KMeans."""
    if roi_bgr.size == 0 or roi_bgr.shape[0] < 4 or roi_bgr.shape[1] < 4:
        return None

    ycrcb = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2YCrCb)
    cr = ycrcb[:, :, 1]
    cb = ycrcb[:, :, 2]
    y_lum = ycrcb[:, :, 0]

    # Broad YCrCb skin mask inclusive of fair to deep complexions
    skin_mask = (cr >= 130) & (cr <= 178) & (cb >= 74) & (cb <= 132)
    pixels = roi_bgr[skin_mask]
    lums = y_lum[skin_mask]

    if len(pixels) < 25:
        # Fallback: take all non-extreme pixels in the ROI
        flat = roi_bgr.reshape(-1, 3)
        flat_lum = y_lum.reshape(-1)
        valid = (flat_lum > 25) & (flat_lum < 240)
        pixels = flat[valid] if np.sum(valid) >= 15 else flat
        lums = flat_lum[valid] if np.sum(valid) >= 15 else flat_lum

    if len(pixels) == 0:
        return None

    # Trim extreme shadows (bottom 15%) and specular highlights (top 12%)
    if len(pixels) >= 20:
        low_q, high_q = np.percentile(lums, [15, 88])
        trimmed = pixels[(lums >= low_q) & (lums <= high_q)]
        if len(trimmed) >= 12:
            pixels = trimmed

    if len(pixels) >= 30:
        unique_count = len(np.unique(pixels, axis=0))
        if unique_count == 1:
            p = pixels[0]
            return int(p[0]), int(p[1]), int(p[2])
        n_clusters = min(3, unique_count)
        kmeans = KMeans(n_clusters=n_clusters, n_init=5, random_state=42)
        labels = kmeans.fit_predict(pixels.astype(np.float32))
        counts = np.bincount(labels)
        dominant_idx = int(np.argmax(counts))
        center = kmeans.cluster_centers_[dominant_idx]
        return int(round(center[0])), int(round(center[1])), int(round(center[2]))

    med = np.median(pixels, axis=0)
    return int(round(med[0])), int(round(med[1])), int(round(med[2]))


def _extract_polygon_roi(img_bgr: np.ndarray, landmarks: Any, indices: list[int]) -> np.ndarray:
    """Extract a masked rectangular crop covering a MediaPipe landmark polygon."""
    h, w = img_bgr.shape[:2]
    pts = np.array(
        [[int(landmarks[idx].x * w), int(landmarks[idx].y * h)] for idx in indices],
        dtype=np.int32,
    )
    x, y, bw, bh = cv2.boundingRect(pts)
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(w, x + bw), min(h, y + bh)
    if x1 <= x0 or y1 <= y0:
        return np.empty((0, 0, 3), dtype=np.uint8)
    return img_bgr[y0:y1, x0:x1]


def _rois_from_landmarks(img_bgr: np.ndarray, landmarks: Any) -> tuple[dict[str, np.ndarray], tuple[int, int, int, int]]:
    h, w = img_bgr.shape[:2]
    xs = [int(lm.x * w) for lm in landmarks]
    ys = [int(lm.y * h) for lm in landmarks]
    x0, y0 = max(0, min(xs)), max(0, min(ys))
    x1, y1 = min(w, max(xs)), min(h, max(ys))
    face_box = (x0, y0, max(1, x1 - x0), max(1, y1 - y0))
    rois = {
        "Forehead": _extract_polygon_roi(img_bgr, landmarks, _FOREHEAD_LANDMARKS),
        "Left Cheek": _extract_polygon_roi(img_bgr, landmarks, _LEFT_CHEEK_LANDMARKS),
        "Right Cheek": _extract_polygon_roi(img_bgr, landmarks, _RIGHT_CHEEK_LANDMARKS),
    }
    return rois, face_box


def _detect_with_mediapipe(img_bgr: np.ndarray) -> tuple[dict[str, np.ndarray], tuple[int, int, int, int] | None, str]:
    """Use MediaPipe FaceLandmarker (Tasks API) or FaceMesh (legacy) to locate forehead and cheek ROIs."""
    if mp is None:
        return {}, None, "Unavailable"

    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    model_path = Path(__file__).resolve().parent.parent / "models" / "face_landmarker.task"

    # Modern MediaPipe Tasks API (>= 0.10.x / 1.x)
    if model_path.exists() and hasattr(mp, "tasks"):
        try:
            from mediapipe.tasks.python.vision import face_landmarker as mp_fl

            options = mp_fl.FaceLandmarkerOptions(
                base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
                num_faces=1,
                min_face_detection_confidence=0.45,
                min_face_presence_confidence=0.45,
            )
            with mp_fl.FaceLandmarker.create_from_options(options) as landmarker:
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
                result = landmarker.detect(mp_image)
                if result.face_landmarks:
                    rois, face_box = _rois_from_landmarks(img_bgr, result.face_landmarks[0])
                    return rois, face_box, "MediaPipe FaceLandmarker"
                return {}, None, "MediaPipe (no face)"
        except Exception:
            pass

    # Legacy MediaPipe Solutions API fallback
    if hasattr(mp, "solutions") and hasattr(mp.solutions, "face_mesh"):
        with mp.solutions.face_mesh.FaceMesh(
            static_image_mode=True,
            max_num_faces=1,
            refine_landmarks=False,
            min_detection_confidence=0.45,
        ) as face_mesh:
            results = face_mesh.process(img_rgb)
            if not results.multi_face_landmarks:
                return {}, None, "MediaPipe (no face)"
            rois, face_box = _rois_from_landmarks(img_bgr, results.multi_face_landmarks[0].landmark)
            return rois, face_box, "MediaPipe FaceMesh"

    return {}, None, "Unavailable"


def _detect_with_opencv_haar(img_bgr: np.ndarray) -> tuple[dict[str, np.ndarray], tuple[int, int, int, int] | None, str]:
    """Fallback face region detector using OpenCV Haar cascade."""
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    cascade = cv2.CascadeClassifier(cascade_path)
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50))

    if len(faces) == 0:
        return {}, None, "Center Fallback"

    # Largest detected face
    x, y, fw, fh = max(faces, key=lambda f: int(f[2]) * int(f[3]))
    face_box = (int(x), int(y), int(fw), int(fh))

    rois = {
        "Forehead": img_bgr[y + int(0.10 * fh):y + int(0.27 * fh), x + int(0.28 * fw):x + int(0.72 * fw)],
        "Left Cheek": img_bgr[y + int(0.48 * fh):y + int(0.68 * fh), x + int(0.18 * fw):x + int(0.38 * fw)],
        "Right Cheek": img_bgr[y + int(0.48 * fh):y + int(0.68 * fh), x + int(0.62 * fw):x + int(0.82 * fw)],
    }
    return rois, face_box, "OpenCV Haar Face"


def analyze_skin_tone(image_bytes: bytes) -> dict[str, Any]:
    """Analyze an uploaded portrait image in-memory and estimate skin tone and undertone.

    Returns a JSON-serializable dictionary with skin HEX, RGB, undertone, depth,
    ITA angle, sampled facial region swatches, and lighting guidance.
    """
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img_bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img_bgr is None:
        raise ValueError("Could not decode image. Please upload a valid JPG, PNG, or WEBP photo.")

    # Resize down to max 900px for snappy processing
    h, w = img_bgr.shape[:2]
    max_dim = max(h, w)
    if max_dim > 900:
        scale = 900.0 / max_dim
        img_bgr = cv2.resize(img_bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
        h, w = img_bgr.shape[:2]

    rois, face_box, detector_used = _detect_with_mediapipe(img_bgr)
    face_detected = bool(rois)

    if not rois:
        rois, face_box, detector_used = _detect_with_opencv_haar(img_bgr)
        face_detected = face_box is not None

    if not rois:
        # Center crop fallback if no clear frontal face was detected
        ch0, ch1 = int(h * 0.25), int(h * 0.75)
        cw0, cw1 = int(w * 0.25), int(w * 0.75)
        center_crop = img_bgr[ch0:ch1, cw0:cw1]
        rois = {"Center Sample": center_crop}
        detector_used = "Center Sample Fallback"

    region_results: list[dict[str, Any]] = []
    weights = {"Forehead": 0.25, "Left Cheek": 0.375, "Right Cheek": 0.375, "Center Sample": 1.0}
    weighted_bgr = np.zeros(3, dtype=np.float64)
    total_weight = 0.0

    for label, roi in rois.items():
        bgr = _extract_skin_bgr_from_roi(roi)
        if bgr is None:
            continue
        rgb = (bgr[2], bgr[1], bgr[0])
        weight = weights.get(label, 0.33)
        weighted_bgr += np.array(bgr, dtype=np.float64) * weight
        total_weight += weight
        region_results.append(
            {
                "region": label,
                "hex": _rgb_to_hex(rgb),
                "rgb": list(rgb),
            }
        )

    if total_weight == 0:
        # Ultimate fallback using center image median
        ch0, ch1 = int(h * 0.30), int(h * 0.70)
        cw0, cw1 = int(w * 0.30), int(w * 0.70)
        med = np.median(img_bgr[ch0:ch1, cw0:cw1].reshape(-1, 3), axis=0)
        final_bgr = (int(med[0]), int(med[1]), int(med[2]))
        region_results = [
            {
                "region": "Sampled Area",
                "hex": _rgb_to_hex((final_bgr[2], final_bgr[1], final_bgr[0])),
                "rgb": [final_bgr[2], final_bgr[1], final_bgr[0]],
            }
        ]
    else:
        avg_bgr = weighted_bgr / total_weight
        final_bgr = (int(round(avg_bgr[0])), int(round(avg_bgr[1])), int(round(avg_bgr[2])))

    final_rgb = (final_bgr[2], final_bgr[1], final_bgr[0])
    skin_hex = _rgb_to_hex(final_rgb)

    l_star, a_star, b_star = _bgr_to_cie_lab(final_bgr)
    depth_label, ita_angle = _classify_depth(l_star, b_star)
    undertone = _classify_undertone(a_star, b_star)
    confidence, lighting_note = _assess_lighting(img_bgr, face_box)

    if not face_detected:
        confidence = "Low"
        lighting_note = (
            "No clear front-facing portrait was detected, so we sampled the center of the image. "
            "Try a front-facing photo in soft daylight for a closer estimate."
        )

    return {
        "skin_hex": skin_hex,
        "skin_rgb": list(final_rgb),
        "undertone": undertone,
        "depth_label": depth_label,
        "ita_angle": ita_angle,
        "lab": {"L": round(l_star, 1), "a": round(a_star, 1), "b": round(b_star, 1)},
        "confidence": confidence,
        "lighting_note": lighting_note,
        "face_detected": face_detected,
        "detector_used": detector_used,
        "regions": region_results,
    }
