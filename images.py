from pathlib import Path

from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

from config import MAX_IMAGE_BYTES, MAX_TAGS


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
