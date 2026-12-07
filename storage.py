import json
import uuid
from datetime import datetime, timezone

from config import PLAYLISTS_FILE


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