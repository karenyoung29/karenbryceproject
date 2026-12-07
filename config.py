from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
# Puts the playlists in playlists.json
PLAYLISTS_FILE = ROOT_DIR / "playlists.json"
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_TAGS = 6
LASTFM_URL = "https://ws.audioscrobbler.com/2.0/"
GEMINI_MODEL = "gemini-3.5-flash-lite"


class APIError(Exception):
    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.status_code = status_code
