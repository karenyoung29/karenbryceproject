import os
from urllib.parse import urlparse

import requests

from config import LASTFM_URL, APIError


def get_tag_tracks(tag: str) -> list[dict[str, str]]:
    api_key = os.getenv("LastFmKey")
    if not api_key:
        raise APIError("LastFmKey is missing. Add it to key.env or your environment.", 503)

    try:
        response = requests.get(
            LASTFM_URL,
            params={
                "method": "tag.getTopTracks",
                "tag": tag,
                "api_key": api_key,
                "format": "json",
                "limit": 10,
            },
            timeout=15,
        )
        response.raise_for_status()
        response_data = response.json()
    except requests.RequestException as error:
        raise APIError("Last.fm could not find songs. Please try again.") from error
    except ValueError as error:
        raise APIError("Last.fm returned an unreadable response. Please try again.") from error

    if not isinstance(response_data, dict):
        raise APIError("Last.fm returned an unreadable response. Please try again.")
    if "error" in response_data:
        message = response_data.get("message", "Last.fm could not find songs for that mood.")
        raise APIError(str(message))

    track_data = response_data.get("tracks")
    if not isinstance(track_data, dict):
        return []
    tracks = track_data.get("track", [])
    if isinstance(tracks, dict):
        tracks = [tracks]
    if not isinstance(tracks, list):
        return []

    songs: list[dict[str, str]] = []
    for track in tracks:
        if not isinstance(track, dict):
            continue
        artist_data = track.get("artist", {})
        artist = artist_data.get("name", "") if isinstance(artist_data, dict) else artist_data
        name = track.get("name", "")
        url = track.get("url", "")
        if not all(isinstance(value, str) and value.strip() for value in (name, artist, url)):
            continue
        parsed_url = urlparse(url)
        if parsed_url.scheme != "https" or parsed_url.hostname not in {"last.fm", "www.last.fm"}:
            continue
        songs.append({"name": name.strip(), "artist": artist.strip(), "url": url.strip()})
    return songs


def get_playlist_songs(tags: list[str]) -> list[dict[str, str]]:
    songs: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for tag in tags:
        for song in get_tag_tracks(tag):
            key = (song["name"].casefold(), song["artist"].casefold())
            if key in seen:
                continue
            seen.add(key)
            songs.append({**song, "matched_tag": tag})

    if len(songs) < 5:
        raise APIError(
            f"Last.fm found only {len(songs)} distinct songs for those tags. "
            "Try adding or changing a mood tag."
        )
    return songs