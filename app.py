from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from config import MAX_IMAGE_BYTES, MAX_TAGS, ROOT_DIR, APIError
from gemini import get_image_tags
from images import clean_tags, load_image
from lastfm import get_playlist_songs
from storage import load_playlists, save_playlist


load_dotenv(ROOT_DIR / ".env")
load_dotenv(ROOT_DIR / "key.env")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_IMAGE_BYTES + 64 * 1024


@app.get("/")
def home() -> str:
    return render_template("home.html")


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
    return render_template("playlists.html", playlists=saved_playlists, read_error=read_error)

@app.errorhandler(413)
def request_too_large(_error):
    return jsonify(error="Image is too large. Choose an image no larger than 10 MB."), _error.code


if __name__ == "__main__":
    app.run(debug=True)