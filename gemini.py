import base64
import json
import os

import requests
from flask import current_app as app

from config import GEMINI_MODEL, APIError
from images import clean_tags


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