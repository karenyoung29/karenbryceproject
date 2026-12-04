# Audience
Moment Music is built for University of Washington students who regularly listen to music, curate playlists, and care about visual aesthetics or mood boards (such as students studying, commuting, or relaxing who want a soundtrack that fits a specific vibe).

Traditional music discovery tools rely on text searches, existing artists, or broad genre labels, which makes it difficult to translate a visual mood, atmosphere, or aesthetic moment (like a rainy Seattle evening, a photo from a walk, or a mood-board image) into a cohesive playlist without manually guessing keywords and hunting for tracks one by one.


# What They Get
Our app bridges that gap by turning an inspiration image into editable mood tags and a ready-to-explore Last.fm playlist. Moment Music connects visual inspiration directly to music discovery in a single workflow, turning an uploaded image into editable mood tags, pulling Last.fm tracks labeled with the tag that matched each song, and automatically saving timestamped playlists to view later so that students don't have to copy prompts, tags, and track links across separate tabs or rely on existing apps that separate mood boards from searchable, tag-steerable song lists.

# Design Choices
Moment Music lives as a Flask web application in the browser, featuring a main creation home page and a saved-playlists view backed by Python routes that communicate with the Google Gemini and Last.fm APIs. It acts when a user loads a page, submits an image for mood analysis, or confirms their edited tags to generate a playlist, pausing in between so the user can review and adjust the AI-suggested tags in the browser. It remembers completed playlists by saving them as JSON files, storing each playlist's id, created_at timestamp, image_name, confirmed tags, and track list (name, artist, url, and matched_tag), while holding active upload and tag edits temporarily in the browser during a session.

When things go wrong, the app handles failures instead of crashing. User mistakes such as missing uploads, non-JPG/PNG files, oversized images (over 10 MB), invalid file headers, or empty tag lists trigger a 400 Bad Request response with messages. Missing API keys return 503 Service Unavailable. External API outages, timeouts, or unreadable responses raise an APIError (502 Bad Gateway). If incomplete track entries are filtered out or Gemini/Last.fm returns too few valid tags or distinct songs (fewer than 5), the app surfaces a clear message prompting the user to adjust their tags or try again.


# Technical Choices
Our app uses Google Gemini API and Last.fm API as its two outside resources, pairs an AI step with a human check as its depth item, and saves each song's name, artist, URL, and matched tag (alongside playlist metadata like id, created_at, image_name, and tags) in JSON. When a user uploads an inspiration image, Gemini analyzes the visual mood and suggests editable mood tags. Then, the user can add, remove, or refine those tags before generating the playlist so human judgment shapes the result rather than leaving it solely to automation. Once the user confirms the tags, Last.fm fetches matching tracks, and the app stores each recommended song's name, artist, url, and matched_tag in JSON so the playlist can be revisited later.

## How To Run
How to run it: numbered steps from a fresh clone (with requirements.txt and .env.example in the repo). Deployed? Add the URL.

1. Clone the repository and enter the folder:
git clone <https://github.com/karenyoung29/karenbryceproject>
cd <karenbryceproject>

2. Create and activate a virtual environment in the interactive terminal:
python -m venv .venv
.\.venv\Scripts\Activate.ps1

3. Install requirements:
pip install -r requirements.txt

4. Copy .env.example to .env (or key.env) and add your API keys:
Copy-Item .env.example .env

5. Then set inside .env:
# GeminiKey=your_gemini_api_key_here
# LastFmKey=your_lastfm_api_key_here

6. Start the Flask app:
python app.py

7. Open http://127.0.0.1:5000 in your browser.


# What's hand-written vs. AI-generated: 
a one-sentence summary and a link to your P3/ai_use.md with more details.

# Limitations and next steps: 
be honest; this is a sign you know your project, not a weakness.

# Limitations
2–4 things it doesn't do well yet, and why. Think about: data (an API with gaps, rate limits, only one city), people (who it doesn't work for yet), and failures you know about but didn't fix. Example: "The trail API has no data outside Washington, so the app only works for local hikes."

# Next steps
the 2–3 changes you'd make next, most important first, and what each would fix. At least one should come from your testing with people. Example: "Testers didn't notice the save button, so we'd move it next to each result."
