Here is my code criteria success, give me pytest code to test in app_test.py
When a user uploads an image, the Gemini API successfully analyzes it and generates at least 3 relevant mood or aesthetic tags.
The Last.fm API retrieves at least 5 song recommendations based on the selected mood tags, displaying each song's title and artist.
When users edit or remove AI-generated mood tags, the app updates the song recommendations to reflect their changes.
Here is a clean test_app.py focused strictly on your Code Success Criteria and backend/API/validation behavior, using pytest and Flask's test_client() with mocked external API calls so tests run fast and reliably without hitting live rate limits.

Adjust the import (from app import app, ...) and any internal helper names to match your module layout if needed.
import io
import json
from pathlib import Path
from unittest.mock import patch
import pytest

# Replace `app` and helper names below if they live in another module (e.g., `from stillframe import app`).
import app as stillframe_app


def make_valid_jpeg() -> bytes:
    # Minimal valid JPEG start/end bytes with magic header FF D8 FF E0
    return b"\xff\xd8\xff\xe0" + (b"\x00" * 32) + b"\xff\xd9"


def make_valid_png() -> bytes:
    # Valid PNG signature bytes
    return b"\x89PNG\r\n\x1a\n" + (b"\x00" * 32)


@pytest.fixture
def client(tmp_path, monkeypatch):
    stillframe_app.app.config["TESTING"] = True
    # Redirect saved playlists to a temporary directory during tests if PLAYPlaylist_DIR / PLAYLISTS_DIR exists
    if hasattr(stillframe_app, "PLAYLISTS_DIR"):
        monkeypatch.setattr(stillframe_app, "PLAYLISTS_DIR", Path(tmp_path / "playlists"))
    with stillframe_app.app.test_client() as test_client:
        yield test_client


def test_upload_image_returns_at_least_three_tags(client):
    mock_tags = ["dreamy", "chill", "rainy", "ambient"]
    with patch.object(stillframe_app, "get_image_tags", return_value=mock_tags):
        response = client.post(
            "/tags",
            data={"image": (io.BytesIO(make_valid_jpeg()), "mood.jpg")},
            content_type="multipart/form-data",
        )

    assert response.status_code == 200
    payload = response.get_json()
    assert isinstance(payload.get("tags"), list)
    assert len(payload["tags"]) >= 3


def test_playlist_returns_at_least_five_songs_with_fields(client):
    mock_songs = [
        {"name": f"Song {i}", "artist": f"Artist {i}", "url": f"https://last.fm/track/{i}", "matched_tag": "chill"}
        for i in range(1, 7)
    ]
    with patch.object(stillframe_app, "get_playlist_songs", return_value=mock_songs):
        response = client.post(
            "/playlist",
            json={"image_name": "mood.jpg", "tags": ["chill", "ambient", "night"]},
        )

    assert response.status_code in (200, 201)
    playlist = response.get_json()
    songs = playlist.get("songs", [])
    assert len(songs) >= 5
    for song in songs:
        assert song.get("name")
        assert song.get("artist")
        assert song.get("url")
        assert song.get("matched_tag")


def test_tag_edits_update_recommendations(client):
    def fake_songs_for_tags(tags):
        primary_tag = tags[0]
        return [
            {
                "name": f"{primary_tag} Track {i}",
                "artist": f"Artist {i}",
                "url": f"https://last.fm/{primary_tag}/{i}",
                "matched_tag": primary_tag,
            }
            for i in range(1, 6)
        ]

    with patch.object(stillframe_app, "get_playlist_songs", side_effect=fake_songs_for_tags):
        first_resp = client.post(
            "/playlist",
            json={"image_name": "mood.jpg", "tags": ["upbeat", "pop", "synth"]},
        )
        edited_resp = client.post(
            "/playlist",
            json={"image_name": "mood.jpg", "tags": ["acoustic", "calm"]},
        )

    assert first_resp.status_code in (200, 201)
    assert edited_resp.status_code in (200, 201)

    first_songs = [s["name"] for s in first_resp.get_json()["songs"]]
    edited_data = edited_resp.get_json()
    edited_songs = [s["name"] for s in edited_data["songs"]]

    assert edited_data["tags"] == ["acoustic", "calm"]
    assert edited_songs != first_songs
    assert all(s["matched_tag"] in {"acoustic", "calm"} for s in edited_data["songs"])


def test_rejects_missing_or_invalid_image(client):
    missing_resp = client.post("/tags", data={}, content_type="multipart/form-data")
    assert missing_resp.status_code == 400

    bad_type_resp = client.post(
        "/tags",
        data={"image": (io.BytesIO(b"not an image"), "notes.txt")},
        content_type="multipart/form-data",
    )
    assert bad_type_resp.status_code == 400


def test_rejects_empty_tags_on_playlist_creation(client):
    response = client.post(
        "/playlist",
        json={"image_name": "mood.jpg", "tags": []},
    )
    assert response.status_code == 400


def test_external_api_error_returns_error_status(client):
    api_error_cls = getattr(stillframe_app, "APIError", RuntimeError)
    err = api_error_cls("Upstream API unavailable")
    if not hasattr(err, "status_code"):
        err.status_code = 502

    with patch.object(stillframe_app, "get_image_tags", side_effect=err):
        response = client.post(
            "/tags",
            data={"image": (io.BytesIO(make_valid_png()), "mood.png")},
            content_type="multipart/form-data",
        )

    assert response.status_code in (502, 503)
    assert "error" in response.get_json()


# AI Use Bryce


