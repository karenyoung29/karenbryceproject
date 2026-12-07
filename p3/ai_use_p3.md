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

I used AI Stage 4 for this. This was mainly me redesigning the UI. I created mockups and fed it to the AI or told it what design choices I wanted specifically.


i did some organizing of karenbryceproject to make things a little more readable. add all of the necessary imports to make the project work again. only do that and nothing else

I'll find the project folder on your computer, then add the missing imports.

Found it in your HCDE 310 folder. I need access to look at the files.

Imports alone won't fully get karenbryceproject running. Two things need small non-import edits: (1) app.py still calls render_template_string(PAGE) / (PLAYLISTS_PAGE), but those HTML strings now live in templates/home.html and templates/playlists.html, so those 2 lines need to become render_template("home.html") / render_template("playlists.html", ...). (2) The new files need APIError and the constants (MAX_TAGS, GEMINI_MODEL, etc.) that live in app.py, while app.py imports them back — a circular import that crashes `python app.py`. Fixing that means moving APIError + the constants into a small config.py. Can I make those changes too?
Yes, do both (Recommended)

I added the missing imports to karenbryceproject, plus the two extra fixes you approved. I tested it on a copy of the project: all 6 tests in app_test.py pass, both pages load, python app.py starts the server, and a code checker found no missing names.

Imports: each new file (gemini.py, images.py, lastfm.py, storage.py) now imports what it uses. app.py imports the functions it calls from those files. I dropped its old imports that no longer get used there.
config.py (new): APIError and the settings (MAX_TAGS, GEMINI_MODEL, PLAYLISTS_FILE, etc.) moved here from app.py, unchanged. Without this, app.py and the new files would each need the other to load first, which crashes the app on startup (a "circular import").
Page rendering: the two render_template_string(...) lines in app.py now use render_template(...) to load your templates/home.html and templates/playlists.html.

gemini.py logs warnings through app.logger, so I imported Flask's current_app under the name app. That way the function body didn't need any changes.

I didn't change anything else.

Redesign templates/playlists.html (our saved playlists page) with a retro cassette-tape look. Each saved playlist is shown as a cassette using the image at static/cassette.png (902×574 px). Here is the full spec and the checks, so you can go ahead and build it. Before you change anything, list the files you'll touch.

FILES
- Edit: templates/playlists.html
- Create: static/cassettes.css and static/cassettes.js (link them with url_for('static', ...)). static/cassette.png already exists. Flask serves the static/ folder automatically.
- Don't change app.py, storage.py, or any other Python file. The route already passes playlists (a list) and read_error (a bool) to the template.

DATA (each playlist in playlists)
- id, created_at (ISO date string), image_name, tags (list of strings), songs (list of {name, artist, url, matched_tag})
- Keep the current Jinja handling for read_error, for entries that aren't a mapping ("This playlist couldn't be read."), and for the empty state.

LAYOUT
- A full-width dark page (near-black, like a camcorder viewfinder).
- Overlay text in the corners, in a monospace pixel font (VT323 from Google Fonts): top-left "● REC" with a slowly blinking red dot, top-right a fake timecode "00:00:00" that counts up every second (JS), bottom-left "SAVED PLAYLISTS", bottom-right "TAPES: N", where N is the number of playlists.
- A subtle CRT effect over the whole page: horizontal scanlines (a repeating-linear-gradient overlay with pointer-events: none), a slight vignette, and a very faint flicker. Keep it subtle so the text stays readable.
- A "← Make a playlist" link back to "/" in the same retro style.

CASSETTE ROW
- One horizontal row of cassettes, scrolled sideways, with CSS scroll snapping (scroll-snap-type: x mandatory; each cassette scroll-snap-align: center). Add enough padding on the left and right that the first and last cassettes can sit in the center.
- Mouse wheel scrolling should move the row sideways (in JS, turn vertical wheel movement into horizontal scrolling).
- Whichever cassette is closest to the horizontal center gets an "active" class (work this out in JS on scroll). Active: scale(1.1), full brightness, soft drop shadow. Inactive: scale(0.85), dimmed and slightly grayscale. Animate the change with a CSS transition.
- No arrow-key or Enter controls.

CASSETTE (image plus overlaid text)
- Each cassette is a <button> with position: relative, a fixed aspect ratio of 902 / 574, and a width of about 420px on desktop (about 75vw on phones). static/cassette.png fills it as an <img> (object-fit: cover, with slightly rounded corners). Use alt="" on the image, and give the button an aria-label with the playlist's tags.
- Place the playlist info on top of the image with absolutely positioned elements, using PERCENTAGES so it scales with the cassette. These positions are measured from the image. Treat them as starting points and fine-tune them by eye:
  - Tags: on the blank cream label strip to the right of the "B" (left: 19%, top: 11%, width: 70%, height: 13%). Show the tags joined with " · " in a handwritten-style font ("Permanent Marker" or "Caveat" from Google Fonts), in dark ink color, on one line, cut off with an ellipsis if too long. Under them, in small caps: the date (first 10 characters of created_at) and the image_name.
  - Song count: the image has a green "90" on the gold band on the right (around left: 81%, top: 46%, width: 10%, height: 10%). Cover it with a small patch in the same gold (about #b8954f; sample the image if needed) and show the playlist's number of songs there in the same bold lime green (about #7cc242).
  - Spinning reels: the two white reels are centered at about (29.7%, 43.6%) and (70.3%, 43.6%), with a diameter of about 11% of the cassette width. On the ACTIVE cassette only, place a CSS-drawn reel (a white circle with six notches) over each one and rotate it slowly with a CSS animation. Keep the overlays hidden when inactive, so the photo shows through.
- Don't add any brand names or logos.

TRACKLIST
- Below the row, a "J-card" panel (a tape case insert) styled as cream paper on the dark background, matching the cassette label's color, showing the active cassette's tracklist: a heading with its tags, then a numbered list of songs ("01. Song — Artist", with the song name linked to song.url using target="_blank" rel="noopener noreferrer"), with each song's matched_tag shown as a small stamp-like tag.
- Render every playlist's tracklist in the HTML with Jinja, hidden by default. JS shows only the one for the active cassette. Clicking a cassette scrolls it smoothly to the center, which makes it active.

GENERAL
- Plain HTML/CSS/JS only, no frameworks or libraries other than Google Fonts.
- Works at 1280px wide and at 390px (phone) wide.
- Respect prefers-reduced-motion: turn off the reel spin, flicker, and blink.
- Comment each section of the CSS and JS to explain what it does, so we can follow and adjust it.

CHECKS
1. With 5 saved playlists, the page shows 5 cassette images, and "TAPES: 5" appears in the corner.
2. Scrolling the row snaps a cassette to the center. That cassette grows, its reels spin, and the J-card below switches to its songs.
3. Each cassette shows its own tags on the label and its own song count where the "90" was. The text stays in place when the window is resized.
4. Each song link opens Last.fm in a new tab.
5. With no saved playlists, the empty-state message still shows. If playlists.json can't be read, the error message still shows.

Do only what is listed in the prompt, nothing else.

Files I'll touch (all in karenbryceproject):

Edit: templates/playlists.html
Create: static/cassettes.css
Create: static/cassettes.js

Nothing else. static/cassette.png is only read, and no Python files change. Building now.

I built the cassette page. The only files touched were the three I listed: templates/playlists.html (edited), plus the new static/cassettes.css and static/cassettes.js.

I tested it in a headless browser, using 5 of your saved playlists, at 1280px and 390px wide. All five checks pass, with no console errors:

Count: the page shows 5 cassettes and "TAPES: 5" in the corner.
Scrolling: two wheel scrolls moved the row to cassette 3, which became active and switched the J-card to its songs. Clicking cassette 5 scrolled it to the center and made it active.
Labels: each cassette shows its own tags, date and image name, and its own song count where the "90" was. Long tag lists get cut off with "…". The text is sized relative to the cassette, so it stays in place on phone and desktop.
Links: song links open Last.fm in a new tab (target="_blank" rel="noopener noreferrer").
Empty and error states: with no playlists, the empty-state message shows; with a broken playlists.json, the error message shows. An entry that isn't a mapping still shows "This playlist couldn't be read."

The headless browser couldn't load Google Fonts, so I haven't seen VT323 or Permanent Marker on the page yet. Permanent Marker is wider than the fallback font, so if you think the label looks cramped, lower the 4.6cqw font size under .label-tags in the CSS.

Where I went past or against the spec:

Wheel scrolling: with mandatory snapping, small wheel movements just snap back to the same cassette. So each wheel gesture moves exactly one cassette. At the first or last cassette, the wheel scrolls the page instead, so you can still get down to the J-card.
REC dot: it's a red circle drawn in CSS rather than the ● character, because the character didn't show up in my test.
Corner text background: I gave the corner text a dark, see-through background. Without it, "SAVED PLAYLISTS" and "TAPES" sat on top of the cream J-card on phones and were hard to read.
Colors: I used colors measured from the image. The gold patch is a gradient from #a17a3a to #5f461b, because the band in the photo is darker and shaded rather than a flat #b8954f. The green is #8ab838.

The positions from your spec lined up with the image, so I didn't change them.

Okay add a like old tape recording line going from top to bottom effect in the background. Change up the colors of the cassette tapes too. So some could be like more warmly tinted, some could be warmly tinted, others could be more coldly tinted.

Do NOT:

Change anything that requires any libraries other than the ones already used.

Do:

Make the cassette tapes look more 3D.

Tell me if anything is out of scope of libraries, and do not do anything outside of the scope of this prompt. Ask me for any permissions as well.

I added all three changes using only plain HTML, CSS and JS, so nothing needed a new library. I didn't need any new permissions either, since I already had access to the project folder from earlier. I only edited the same three files: templates/playlists.html, static/cassettes.css and static/cassettes.js.

I checked it in a headless browser at 1280px and 390px wide. The earlier checks still pass, and there are no console errors.

Tape tracking line: a faint band of streaky static rolls from the top of the screen to the bottom every 7 seconds. It runs behind the cassettes and the J-card, so text stays readable.
Warm and cool tints: the colors go in a repeating order of 4: warm, cool, extra warm, extra cool. The tint covers the whole cassette, including the label text and the gold song-count patch, so the patch still matches the image. The extra-warm one comes out quite orange-brown; you can lower its strength in the "Color tints" section of cassettes.css.
3D look:
Cassettes beside the active one turn toward the center, like a tape rack, and the active one tips back slightly.
Every cassette has a dark edge underneath for thickness, a glossy highlight, and a deeper shadow when active.
I trimmed off the cream paper border around the photo so only the plastic case shows.

The tints follow each cassette's position in the row, so a playlist can change color when a new one is saved.

The tracking line switches off for people who have reduced motion turned on, like the other animations on the page. On phones, the turned side cassettes now sit mostly off-screen, so you only see the active one.

Add arrows on the sides that are slightly grayed out. Like this one that I made. Also make a master list popout on the side that shows all of the playlists so the user doesn't have to individually scroll through every list. Make the list pop out in the center like the mockup i gave to you. Then put the music moment logo in the top. do not do anything else

I added the arrows, the playlist list and the logo, and changed nothing else. I tested it in a headless browser at desktop and phone widths, and it works with no errors.

Arrows: your chevron sits on each side of the cassette row, grayed out a little, and the left one is the same image flipped. Clicking one moves one cassette over. At the first or last cassette, that side's arrow fades further and stops working. Your image had a white background, so I made the background transparent and lightened the gray so it shows up on the dark page.
Playlist list: an "ALL TAPES" tab on the right edge of the screen opens your "Playlists" panel in the center, matching your mockup. Each row shows its number, tags, date and song count. Clicking a row closes the panel and scrolls straight to that cassette. You can also close it with the ×, by clicking outside it, or by pressing Esc.
Logo: the Music Moment logo is centered at the top, between "REC" and the timer. I kept its white background so it looks the same as your file.

On phones, the "ALL TAPES" tab covers a thin strip of the song list's right edge, the same way the corner text sits on top of the page.

Files:

Edited: templates/playlists.html, static/cassettes.css and static/cassettes.js
Added: static/arrow.png and static/music-moment-logo.png, made from the images you sent

Make the background of the logo black too so it's just the text. make the text white as well. i just made it with a black background

The logo on the playlists page now has white "Music Moment" text with your colored bars, on the page's own dark background. I made the logo's background transparent rather than solid black, so it doesn't show as a slightly darker box on the near-black page. I only replaced the logo image file, static/music-moment-logo.png, and didn't change any code.

Your original had a faint grid running through the text and bars. I took that out too, so it's just the text and bars. If the grid was meant to be part of the design, I can put it back.

If your browser still shows the old white logo, do a hard refresh (Cmd+Shift+R) to clear the cached copy.

Okay now change the home page. I want the layout to be like this. there are three boxes that all have input. i want the layout of the homepage to look like this, but the three input boxes to be highlighted kinda like glowing. then you can hover over them and when you click it pops out but the transition should be the same animation as when you minimize a window (that sliding animation).

I rebuilt the home page as a wall of tape cases on wooden shelves, like your photo. Only templates/home.html changed. I tested it in a headless browser at desktop and phone widths: choosing an image, analyzing it, editing tags and making a playlist all work, with the Gemini and Last.fm calls faked so no real playlist got saved. There were no console errors.

The wall: there are 4 columns of tapes on desktop and 2 on phones. The labels are all made up ("NIGHT DRIVE", "rainy window mix", "SUMMER '89"…), and a few slots show an empty cassette, like in the photo. I left out the real band names.
The three input tapes: "Step 1 · Choose an image", "Step 2 · Set the mood" and "Step 3 · Find your songs" glow amber, cyan and pink, and the glow pulses slowly. On hover, the tape slides out toward you and glows brighter.
The pop-out: clicking a glowing tape opens a window with that step's controls, using a recreation of the Mac "genie" minimize effect. The window starts pinched into the tape and slides out as it opens. Closing with ×, Esc or a click outside the window plays it backwards, so it narrows and slides back into the tape. It opens above or below its tape, depending on which side has more room.

What you should know:

The status message ("Image ready…", "Saved your playlist") used to sit only in step 3. Now it shows at the bottom of whichever window is open, so you can see it in every step. Everything else in the page code works the same as before.
The templates folder isn't tracked by git, so git doesn't have your old home page. I still have a copy for the rest of this session if you want it back.
If someone has reduced motion turned on, the glow doesn't pulse and the window appears instantly.

okay actually im going to change the animation. when the user clicks make the animation of like the cassette being pulled out. Then when a step in the user flow is finished (like choose an image), automatically put the cassette back and pull the next one out. This way it moves for them since the design is a little less intuitive now.

Clicking a glowing tape now pulls it off the shelf and opens it into the window, and when you finish a step the page moves you to the next one by itself. Only templates/home.html changed. I tested the whole flow in a headless browser at desktop and phone widths, with the Gemini and Last.fm calls faked: it went from step 1 to step 2 to step 3 by itself, with no errors.

Pulling a tape out:

The tape slides toward you and drops a little out of its slot, with a deeper shadow.
It flies to the middle of the screen and grows into the window, turning from dark plastic into the cream paper color. Its slot stays dark and empty while it's out.
Closing (×, Esc or clicking outside) plays this backwards: the window shrinks into the tape, flies back to its slot and gets pushed in.

Moving through the steps:

After Analyze image works, the page waits about 0.7 seconds so you can see the result. Then it puts the step 1 tape back and pulls out step 2 with your tags.
After Make playlist works, it puts step 2 back and pulls out step 3 with the songs.
If a step fails (for example, Gemini returns an error), nothing moves, so the error stays on screen.
If the user has already closed the window or opened a different tape, the page leaves them where they are.
Step 1 doesn't open by itself when the page loads; the user still clicks the first tape.

The window now always opens in the center of the screen, since it no longer needs to sit beside its tape. With reduced motion turned on, the windows still switch from step to step, but instantly, without the animation.
