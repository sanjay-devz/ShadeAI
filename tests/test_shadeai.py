"""End-to-end tests for shadeAI database, CV pipeline, pages, and APIs."""

from __future__ import annotations

import io
from pathlib import Path

import cv2
import numpy as np
import pytest

from app import create_app
from shadeai.analyzer import analyze_skin_tone


def _make_portrait_png_bytes(rgb: tuple[int, int, int]) -> bytes:
    """Create a synthetic portrait PNG image in memory with a uniform skin-coloured center."""
    img = np.full((320, 320, 3), 240, dtype=np.uint8)
    bgr = (rgb[2], rgb[1], rgb[0])
    cv2.ellipse(img, (160, 160), (90, 115), 0, 0, 360, bgr, -1)
    ok, buf = cv2.imencode(".png", img)
    assert ok
    return buf.tobytes()


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_shadeai.db"
    app = create_app({"TESTING": True, "DATABASE": str(db_file), "SECRET_KEY": "test-secret"})
    with app.test_client() as test_client:
        yield test_client


def test_analyzer_estimates_warm_and_cool_undertones() -> None:
    # Warm golden-tan tone (higher yellow b* relative to red a*)
    warm_bytes = _make_portrait_png_bytes((212, 165, 118))
    warm_res = analyze_skin_tone(warm_bytes)
    assert warm_res["skin_hex"].startswith("#")
    assert warm_res["undertone"] == "Warm"
    assert len(warm_res["regions"]) >= 1

    # Cool rosy-fair tone (higher red a* relative to yellow b*)
    cool_bytes = _make_portrait_png_bytes((218, 178, 182))
    cool_res = analyze_skin_tone(cool_bytes)
    assert cool_res["undertone"] == "Cool"


def test_analyzer_rejects_corrupt_bytes() -> None:
    with pytest.raises(ValueError, match="Could not decode image"):
        analyze_skin_tone(b"not-an-image")


def test_public_pages_render(client) -> None:
    for path in ["/", "/analyze", "/results", "/palettes", "/outfits", "/login", "/signup"]:
        resp = client.get(path)
        assert resp.status_code == 200, f"Expected 200 for {path}, got {resp.status_code}"


def test_protected_pages_redirect_when_logged_out(client) -> None:
    for path in ["/dashboard", "/collections", "/profile"]:
        resp = client.get(path, follow_redirects=False)
        assert resp.status_code == 302
        assert "/login" in resp.headers["Location"]


def test_guest_analysis_claimed_on_signup_and_saved_collections_flow(client) -> None:
    # 1. Guest uploads photo via /api/analyze
    png_bytes = _make_portrait_png_bytes((205, 160, 115))
    resp = client.post(
        "/api/analyze",
        data={"photo": (io.BytesIO(png_bytes), "portrait.png")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 200
    payload = resp.get_json()
    assert payload["ok"] is True
    analysis_id = payload["analysis_id"]

    # 2. Results page renders for guest
    res_page = client.get(f"/results/{analysis_id}")
    assert res_page.status_code == 200
    assert payload["result"]["skin_hex"].encode() in res_page.data

    # 3. Unauthenticated save returns 401
    unauth_save = client.post(
        "/api/save-colour",
        json={"name": "Clay Rose", "hex": "#C5795D", "category": "Core", "undertone": "Warm"},
    )
    assert unauth_save.status_code == 401

    # 4. Sign up and verify guest analysis was claimed on dashboard
    signup_resp = client.post(
        "/signup",
        data={"name": "Maya", "email": "maya@example.com", "password": "password123"},
        follow_redirects=True,
    )
    assert signup_resp.status_code == 200
    assert b"Maya" in signup_resp.data
    assert payload["result"]["skin_hex"].encode() in signup_resp.data

    # 5. Save a colour and an outfit, then view collections
    save_col_resp = client.post(
        "/api/save-colour",
        json={"name": "Clay Rose", "hex": "#C5795D", "category": "Core", "undertone": "Warm"},
    )
    assert save_col_resp.status_code == 200
    saved_colour_id = save_col_resp.get_json()["saved"]["id"]

    save_out_resp = client.post("/api/save-outfit", json={"outfit_id": "warm-casual-1"})
    assert save_out_resp.status_code == 200
    saved_outfit_id = save_out_resp.get_json()["saved"]["id"]

    # Create a custom collection
    create_col_resp = client.post(
        "/collections/create",
        data={"name": "Autumn Festive", "description": "Warm tones"},
        follow_redirects=True,
    )
    assert create_col_resp.status_code == 200
    assert b"Autumn Festive" in create_col_resp.data
    assert b"Clay Rose" in create_col_resp.data
    assert b"Sunday Linen" in create_col_resp.data

    # 6. Remove saved items
    assert client.post(f"/api/remove-colour/{saved_colour_id}").get_json()["ok"] is True
    assert client.post(f"/api/remove-outfit/{saved_outfit_id}").get_json()["ok"] is True

    # 7. Update profile preferences & clear history
    prof_resp = client.post(
        "/profile",
        data={
            "action": "update_profile",
            "name": "Maya R.",
            "occasions": ["Casual", "Traditional Wear"],
            "privacy_mode": "discard_photo",
            "bio_note": "Love warm earthy tones",
        },
        follow_redirects=True,
    )
    assert prof_resp.status_code == 200
    assert b"Maya R." in prof_resp.data

    clear_resp = client.post("/profile", data={"action": "clear_history"}, follow_redirects=True)
    assert clear_resp.status_code == 200
    assert b"Analyses stored: <strong>0</strong>" in clear_resp.data


def test_form_post_analyze_redirects_to_results(client) -> None:
    png_bytes = _make_portrait_png_bytes((210, 168, 130))
    resp = client.post(
        "/analyze",
        data={"photo": (io.BytesIO(png_bytes), "selfie.png")},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Undertone" in resp.data
    assert b"Colours to" in resp.data
