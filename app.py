import base64
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template_string, request
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename


ROOT_DIR = Path(__file__).resolve().parent
# Puts the playlists in playlists.json
PLAYLISTS_FILE = ROOT_DIR / "playlists.json"
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_TAGS = 6
LASTFM_URL = "https://ws.audioscrobbler.com/2.0/"
GEMINI_MODEL = "gemini-3.5-flash-lite"

load_dotenv(ROOT_DIR / ".env")
load_dotenv(ROOT_DIR / "key.env")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_IMAGE_BYTES + 64 * 1024


class APIError(Exception):
    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.status_code = status_code


PAGE = r"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Stillframe - music from a moment</title>
  <style>
    :root {
      color-scheme: light;
      font-family: "Segoe UI", Arial, sans-serif;
      color: #252b2a;
      background: #f3f1e9;
      font-synthesis: none;
    }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; }
    header {
      display: flex; justify-content: space-between; align-items: center;
      max-width: 1080px; margin: auto; padding: 26px 28px;
    }
    .brand { color: #253e38; font-size: 1.15rem; font-weight: 750; letter-spacing: .04em; }
    header a { color: #52635c; text-decoration: none; font-size: .92rem; }
    main { max-width: 1080px; margin: 18px auto 80px; padding: 0 28px; }
    .intro { max-width: 660px; margin: 0 auto 34px; text-align: center; }
    .eyebrow { color: #8a6743; font-size: .75rem; font-weight: 700; letter-spacing: .17em; text-transform: uppercase; }
    h1 { margin: 10px 0; color: #253e38; font-family: Georgia, serif; font-size: clamp(2.2rem, 5vw, 3.6rem); font-weight: 500; }
    .intro p { color: #67736d; line-height: 1.65; }
    .steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
    .panel {
      min-width: 0; padding: 24px; border: 1px solid #e5e0d4; border-radius: 18px;
      background: #fffefa; box-shadow: 0 12px 35px #3142380b;
    }
    .step-title { display: flex; gap: 10px; align-items: center; margin: 0 0 16px; color: #30483e; font-size: 1rem; }
    .step-number {
      display: grid; width: 27px; height: 27px; place-items: center; border-radius: 50%;
      background: #e8eee8; color: #3c6557; font-size: .8rem;
    }
    .upload-box {
      display: grid; min-height: 214px; place-items: center; overflow: hidden;
      border: 1.5px dashed #b7c3b9; border-radius: 13px; background: #f8f8f2; text-align: center;
    }
    .upload-box img { display: none; width: 100%; height: 214px; object-fit: cover; }
    .upload-prompt { padding: 24px; color: #69756e; line-height: 1.6; }
    .upload-prompt strong { display: block; margin-bottom: 5px; color: #344b40; }
    input[type=file] { display: none; }
    .button, .file-button {
      display: inline-flex; min-height: 42px; align-items: center; justify-content: center;
      padding: 0 18px; border: 0; border-radius: 9px; background: #355a4b;
      color: white; cursor: pointer; font: inherit; font-weight: 650; text-decoration: none;
    }
    .button:hover, .file-button:hover { background: #29493d; }
    .button:disabled { cursor: wait; opacity: .58; }
    .button.secondary { border: 1px solid #d6ddd4; background: #fffefa; color: #355a4b; }
    .button.secondary:hover { background: #f3f6f0; }
    .full { width: 100%; margin-top: 14px; }
    .hint { margin: 10px 0 0; color: #818981; font-size: .82rem; }
    .tag-list { display: flex; min-height: 72px; align-content: flex-start; flex-wrap: wrap; gap: 8px; }
    .tag {
      display: inline-flex; align-items: center; gap: 8px; padding: 7px 10px;
      border-radius: 999px; background: #e9f0e9; color: #365447; font-size: .87rem;
    }
    .tag.user { background: #f4e9d8; color: #76552d; }
    .tag button { padding: 0; border: 0; background: none; color: inherit; cursor: pointer; font-size: 1rem; }
    .tag-note { margin: -5px 0 15px; color: #7d867e; font-size: .82rem; }
    .tag-entry { display: flex; gap: 8px; margin-top: 12px; }
    .tag-entry input {
      min-width: 0; flex: 1; padding: 10px 12px; border: 1px solid #dce0d8;
      border-radius: 9px; background: white; font: inherit;
    }
    .playlist { margin-top: 22px; }
    .playlist:empty { display: none; }
    .playlist-heading { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 10px; align-items: center; }
    .playlist-heading h2 { margin: 0; color: #253e38; font-family: Georgia, serif; font-weight: 500; }
    .song-list { display: grid; gap: 8px; margin-top: 14px; }
    .song {
      display: flex; justify-content: space-between; gap: 14px; align-items: center;
      padding: 12px 14px; border: 1px solid #ece8de; border-radius: 10px;
    }
    .song a { color: #304f43; font-weight: 650; text-decoration: none; }
    .song a:hover { text-decoration: underline; }
    .song small { display: block; margin-top: 3px; color: #7a837c; }
    .song-tag { flex: 0 0 auto; color: #806544; font-size: .78rem; }
    .status { min-height: 22px; margin: 12px 0 0; color: #617168; font-size: .88rem; }
    .status.error { color: #a23e35; }
    .hidden { display: none !important; }
    @media (max-width: 780px) {
      .steps { grid-template-columns: 1fr; }
      .upload-box, .upload-box img { min-height: 190px; height: 190px; }
      main { margin-top: 4px; }
    }
  </style>
</head>
<body>
  <header>
    <div class="brand">STILLFRAME</div>
    <a href="/playlists">Your playlists</a>
  </header>
  <main>
    <section class="intro">
      <div class="eyebrow">A soundtrack for what you see</div>
      <h1>Make a playlist from a moment.</h1>
      <p>Share an image, shape its mood with a few tags, and find songs that feel like it.</p>
    </section>
    <section class="steps" aria-label="Playlist creation steps">
      <article class="panel">
        <h2 class="step-title"><span class="step-number">1</span> Choose an image</h2>
        <label class="upload-box" for="image">
          <span class="upload-prompt" id="upload-prompt">
            <strong>Drop your inspiration here</strong>
            or choose a JPG or PNG, up to 10 MB
          </span>
          <img id="preview" alt="Your selected inspiration image">
        </label>
        <input id="image" type="file" accept=".jpg,.jpeg,.png,image/jpeg,image/png">
        <button class="button full" id="analyze" type="button" disabled>Analyze image</button>
        <p class="hint" id="image-name"></p>
      </article>
      <article class="panel">
        <h2 class="step-title"><span class="step-number">2</span> Set the mood</h2>
        <p class="tag-note">Here are the moods we thought of. Edit them as you like.</p>
        <div class="tag-list" id="tags" aria-live="polite"></div>
        <div class="tag-entry">
          <input id="new-tag" type="text" maxlength="40" placeholder="Add a mood or genre" aria-label="New mood or genre">
          <button class="button secondary" id="add-tag" type="button">Add</button>
        </div>
        <button class="button full" id="make-playlist" type="button" disabled>Make playlist</button>
      </article>
      <article class="panel">
        <h2 class="step-title"><span class="step-number">3</span> Find your songs</h2>
        <p class="tag-note">Your playlist will appear here, with links to Last.fm.</p>
        <div id="playlist" class="playlist"></div>
        <p class="status" id="status" role="status" aria-live="polite">Start by choosing an image.</p>
      </article>
    </section>
  </main>
  <script>
    const imageInput = document.getElementById("image");
    const preview = document.getElementById("preview");
    const uploadPrompt = document.getElementById("upload-prompt");
    const analyzeButton = document.getElementById("analyze");
    const makeButton = document.getElementById("make-playlist");
    const tagInput = document.getElementById("new-tag");
    const tagList = document.getElementById("tags");
    const statusText = document.getElementById("status");
    const playlistBox = document.getElementById("playlist");
    let imageFile = null;
    let tags = [];
    let previewUrl = null;

    function setStatus(message, isError = false) {
      statusText.textContent = message;
      statusText.classList.toggle("error", isError);
    }

    function renderTags() {
      tagList.replaceChildren();
      tags.forEach((tag, index) => {
        const chip = document.createElement("span");
        chip.className = `tag${tag.source === "user" ? " user" : ""}`;
        const name = document.createElement("span");
        name.textContent = tag.name;
        const remove = document.createElement("button");
        remove.type = "button";
        remove.setAttribute("aria-label", `Remove ${tag.name}`);
        remove.textContent = "×";
        remove.addEventListener("click", () => {
          tags.splice(index, 1);
          renderTags();
        });
        chip.append(name, remove);
        tagList.append(chip);
      });
      makeButton.disabled = tags.length === 0;
      document.getElementById("add-tag").disabled = tags.length >= 6;
    }

    function addTag() {
      const name = tagInput.value.trim().replace(/\s+/g, " ");
      if (!name || tags.length >= 6 || tags.some(tag => tag.name.toLowerCase() === name.toLowerCase())) return;
      tags.push({name, source: "user"});
      tagInput.value = "";
      renderTags();
    }

    document.getElementById("add-tag").addEventListener("click", addTag);
    tagInput.addEventListener("keydown", event => {
      if (event.key === "Enter") {
        event.preventDefault();
        addTag();
      }
    });

    imageInput.addEventListener("change", () => {
      const file = imageInput.files[0];
      if (!file) return;
      const validType = ["image/jpeg", "image/png"].includes(file.type);
      if (!validType || file.size > 10 * 1024 * 1024) {
        imageInput.value = "";
        imageFile = null;
        analyzeButton.disabled = true;
        setStatus("Choose a JPG or PNG image that is no larger than 10 MB.", true);
        return;
      }
      imageFile = file;
      if (previewUrl) URL.revokeObjectURL(previewUrl);
      previewUrl = URL.createObjectURL(file);
      preview.src = previewUrl;
      preview.style.display = "block";
      uploadPrompt.classList.add("hidden");
      document.getElementById("image-name").textContent = file.name;
      analyzeButton.disabled = false;
      tags = [];
      renderTags();
      playlistBox.replaceChildren();
      setStatus("Image ready. Analyze it to find its mood.");
    });

    analyzeButton.addEventListener("click", async () => {
      if (!imageFile) return;
      const body = new FormData();
      body.append("image", imageFile);
      analyzeButton.disabled = true;
      setStatus("Reading image...");
      try {
        const response = await fetch("/tags", {method: "POST", body});
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Could not analyze the image.");
        tags = result.tags.map(name => ({name, source: "ai"}));
        renderTags();
        setStatus("Review the tags, then make your playlist.");
      } catch (error) {
        setStatus(error.message, true);
      } finally {
        analyzeButton.disabled = false;
      }
    });

    makeButton.addEventListener("click", async () => {
      if (!imageFile || tags.length === 0) return;
      makeButton.disabled = true;
      playlistBox.replaceChildren();
      setStatus("Finding songs that match...");
      try {
        const response = await fetch("/playlist", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({image_name: imageFile.name, tags: tags.map(tag => tag.name)})
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Could not make a playlist.");
        renderPlaylist(result);
        setStatus("Saved your playlist");
      } catch (error) {
        setStatus(error.message, true);
      } finally {
        makeButton.disabled = tags.length === 0;
      }
    });

    function renderPlaylist(playlist) {
      const heading = document.createElement("div");
      heading.className = "playlist-heading";
      const title = document.createElement("h2");
      title.textContent = "Your image-inspired playlist";
      heading.append(title);
      const matchedTags = document.createElement("p");
      matchedTags.className = "tag-note";
      matchedTags.textContent = `For: ${playlist.tags.join(", ")}`;
      const list = document.createElement("div");
      list.className = "song-list";
      playlist.songs.forEach(song => {
        const row = document.createElement("div");
        row.className = "song";
        const details = document.createElement("div");
        const link = document.createElement("a");
        link.href = song.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = song.name;
        const artist = document.createElement("small");
        artist.textContent = song.artist;
        details.append(link, artist);
        const match = document.createElement("span");
        match.className = "song-tag";
        match.textContent = song.matched_tag;
        row.append(details, match);
        list.append(row);
      });
      playlistBox.replaceChildren(heading, matchedTags, list);
    }
  </script>
</body>
</html>
"""


def clean_tags(raw_tags: list[object]) -> list[str]:
    cleaned: list[str] = []
    seen: set[str] = set()
    for raw_tag in raw_tags:
        if not isinstance(raw_tag, str):
            continue
        tag = " ".join(raw_tag.strip().split()).lower()
        if tag and tag not in seen:
            seen.add(tag)
            cleaned.append(tag)
        if len(cleaned) == MAX_TAGS:
            break
    return cleaned


def load_image(uploaded_file: object) -> tuple[bytes, str, str]: # Loads and validates an uploaded image file, returning its bytes, MIME type, and a safe filename
    filename = getattr(uploaded_file, "filename", "") # Reads the filename attribute from the uploaded file object
    if not filename:
        raise ValueError("Choose a JPG or PNG image first.") # Prompts the user to select an image if no filename is provided

    suffix = Path(filename).suffix.lower() # Extracts the file extension (suffix) from the filename and converts it to lowercase
    mime_types = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"} # Defines a dictionary mapping file extensions to their corresponding MIME types
    mime_type = mime_types.get(suffix)
    if mime_type is None:
        raise ValueError("Unsupported image type. Choose a JPG or PNG.") # Prompts the user to select a supported image type

    image_bytes = uploaded_file.stream.read(MAX_IMAGE_BYTES + 1) # Reads the image data from the uploaded file stream, allowing for a maximum size of MAX_IMAGE_BYTES + 1 to check for oversized files
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise RequestEntityTooLarge(
            description="Image is too large. Choose an image no larger than 10 MB."
        ) # Prompts the user to select a smaller image if the uploaded image exceeds the maximum allowed size
    if not image_bytes:
        raise ValueError("The selected image is empty.") # Prompts the user to select a non-empty image if the uploaded image has no data
    if mime_type == "image/png" and not image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("The selected file is not a valid image. Select another image.") # Prompts the user to select a valid PNG image
    if mime_type == "image/jpeg" and not image_bytes.startswith(b"\xff\xd8\xff"):
        raise ValueError("The selected file is not a valid image. Select another image.") # Prompts the user to select a valid JPG image

    safe_name = secure_filename(filename) or f"inspiration{suffix}" # Generates a safe filename for the uploaded image, using the original filename or a default name if the original is not safe
    return image_bytes, mime_type, safe_name # Returns the image data, MIME type, and safe filename as a tuple


def get_image_tags(image_bytes: bytes, mime_type: str) -> list[str]:
    api_key = os.getenv("GeminiKey")
    if not api_key:
        raise APIError("GeminiKey is missing. Add it to key.env or your environment.", 503)

    prompt = (
        "Look at this image and describe its mood and aesthetic. Return 3 to 6 short "
        'music tags such as "melancholic", "chill", "dream pop", or "lo-fi". '
        'Respond only with JSON in this format: {"tags": ["tag1", "tag2"]}.'
    )
    endpoint = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent"
    )
    payload = {
        "contents": [{
            "parts": [
                {"inline_data": {
                    "mime_type": mime_type,
                    "data": base64.b64encode(image_bytes).decode("ascii"),
                }},
                {"text": prompt},
            ]
        }],
        "generationConfig": {"responseMimeType": "application/json"},
    }

    try:
        response = requests.post(
            endpoint,
            headers={"x-goog-api-key": api_key},
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        response_data = response.json()
    except requests.HTTPError as error:
        response = error.response
        status_code = response.status_code if response is not None else 502
        provider_message = "No additional details from Google."
        if response is not None:
            try:
                error_data = response.json().get("error", {})
                if isinstance(error_data, dict):
                    provider_message = str(error_data.get("message", provider_message))
            except (AttributeError, ValueError):
                pass
        provider_message = provider_message.replace(api_key, "[redacted]")
        app.logger.warning("Gemini API returned HTTP %s: %s", status_code, provider_message)
        if status_code == 404:
            message = f"Gemini model '{GEMINI_MODEL}' was not found. Check the configured model."
        elif status_code == 429:
            message = "Gemini rate limit or quota reached. Please wait and try again."
        else:
            message = f"Gemini API request failed (HTTP {status_code}): {provider_message}"
        raise APIError(message) from error
    except requests.Timeout as error:
        app.logger.warning("Gemini request timed out.")
        raise APIError("Gemini request timed out. Check your connection and try again.") from error
    except requests.RequestException as error:
        app.logger.warning("Could not connect to the Gemini API: %s", type(error).__name__)
        raise APIError("Could not connect to Gemini. Check your connection and try again.") from error
    except ValueError as error:
        raise APIError("Gemini returned an unreadable response. Please try again.") from error

    if not isinstance(response_data, dict):
        raise APIError("Gemini returned an unreadable response. Please try again.")
    try:
        response_text = response_data["candidates"][0]["content"]["parts"][0]["text"]
        tag_data = json.loads(response_text)
        raw_tags = tag_data["tags"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as error:
        raise APIError("Gemini did not return valid mood tags. Please try another image.") from error

    if not isinstance(raw_tags, list) or any(not isinstance(tag, str) for tag in raw_tags):
        raise APIError("Gemini did not return valid mood tags. Please try another image.")
    tags = clean_tags(raw_tags)
    if len(tags) < 3:
        raise APIError("Gemini returned fewer than 3 mood tags. Please analyze the image again.")
    return tags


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

# if the playlist doesn't exist then return empty list and add to end of empty list
def load_playlists() -> list[dict[str, object]]:
    # Returns every saved playlist from playlists.json, oldest first
    if not PLAYLISTS_FILE.exists():
        return []  # No playlists have been saved yet
    with PLAYLISTS_FILE.open("r", encoding="utf-8") as playlists_file:
        return json.load(playlists_file)


def write_playlists(playlists: list[dict[str, object]]) -> None:
    # Overwrites playlists.json with the full list of playlists
    with PLAYLISTS_FILE.open("w", encoding="utf-8") as playlists_file:
        json.dump(playlists, playlists_file, ensure_ascii=False, indent=2)
        playlists_file.write("\n")

# loads the playlists with load playlist function, adds new playlists to end of playlists json file, and then saves the file
def save_playlist(image_name: str, tags: list[str], songs: list[dict[str, str]]) -> dict[str, object]:
    playlist = {
        "id": uuid.uuid4().hex,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "image_name": image_name,
        "tags": tags,
        "songs": songs,
    }
    playlists = load_playlists()  # Load
    playlists.append(playlist)  # Change: new playlist goes at the end of the list
    write_playlists(playlists)  # Save
    return playlist


@app.get("/")
def home() -> str:
    return render_template_string(PAGE)


@app.post("/tags")
def analyze_image():
    uploaded_file = request.files.get("image")
    if uploaded_file is None:
        return jsonify(error="Choose a JPG or PNG image first."), 400
    try:
        image_bytes, mime_type, _ = load_image(uploaded_file)
        tags = get_image_tags(image_bytes, mime_type)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    except APIError as error:
        return jsonify(error=str(error)), error.status_code
    return jsonify(tags=tags)


@app.post("/playlist")
def create_playlist():
    payload = request.get_json()
    if not isinstance(payload, dict):
        return jsonify(error="Send the final mood tags as JSON."), 400

    raw_tags = payload.get("tags")
    if not isinstance(raw_tags, list) or any(not isinstance(tag, str) for tag in raw_tags):
        return jsonify(error="Add at least one mood tag."), 400
    if len(raw_tags) > MAX_TAGS:
        return jsonify(error=f"Use no more than {MAX_TAGS} mood tags."), 400
    tags = clean_tags(raw_tags)
    if not tags:
        return jsonify(error="Add at least one mood tag."), 400

    image_name = payload.get("image_name")
    if not isinstance(image_name, str) or not image_name.strip():
        return jsonify(error="Choose an inspiration image first."), 400
    safe_name = secure_filename(Path(image_name).name) or "inspiration-image"

    try:
        songs = get_playlist_songs(tags)
        playlist = save_playlist(safe_name, tags, songs)
    except APIError as error:
        return jsonify(error=str(error)), error.status_code
    return jsonify(playlist), 201


@app.get("/playlists")
def list_playlists():
    # Always show the page, even if playlists.json is damaged or can't be opened
    try:
        saved_playlists = load_playlists()  # Reads playlists.json with json.load; newest playlists are at the end
        read_error = not isinstance(saved_playlists, list)  # The file should hold a list of playlists
    except (OSError, ValueError):  # ValueError covers json.JSONDecodeError
        read_error = True
    if read_error:
        saved_playlists = []
    return render_template_string(PLAYLISTS_PAGE, playlists=saved_playlists, read_error=read_error)


PLAYLISTS_PAGE = r"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Your playlists - Stillframe</title>
  <style>
    body { max-width: 800px; margin: 48px auto; padding: 0 24px; color: #252b2a; background: #f3f1e9; font: 16px "Segoe UI", Arial, sans-serif; }
    a { color: #355a4b; }
    h1 { color: #253e38; font: 500 2.5rem Georgia, serif; }
    article { margin: 18px 0; padding: 20px; border: 1px solid #e5e0d4; border-radius: 14px; background: #fffefa; }
    h2 { margin-top: 0; color: #30483e; font: 500 1.35rem Georgia, serif; }
    li { margin: 8px 0; }
    small { display: block; margin-top: 6px; color: #748078; }
  </style>
</head>
<body>
  <p><a href="/">← Make a playlist</a></p>
  <h1>Your playlists</h1>
  {% if read_error %}
    <p>Your saved playlists couldn't be read.</p>
  {% elif playlists %}
    {% for playlist in playlists %}
      {% if playlist is not mapping %}
      <article>
        <p>This playlist couldn't be read.</p>
      </article>
      {% else %}
      <article>
        <h2>{{ playlist.image_name }}</h2>
        <p>Tags: {{ playlist.tags | join(", ") }}</p>
        <ul>
          {% for song in playlist.songs %}
            <li><a href="{{ song.url }}" target="_blank" rel="noopener noreferrer">{{ song.name }}</a> — {{ song.artist }}</li>
          {% endfor %}
        </ul>
        <small>Created {{ playlist.created_at }}</small>
      </article>
      {% endif %}
    {% endfor %}
  {% else %}
    <p>No playlists yet. Choose an image to get started.</p>
  {% endif %}
</body>
</html>
"""


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify(error="Image is too large. Choose an image no larger than 10 MB."), _error.code


if __name__ == "__main__":
    app.run(debug=True)