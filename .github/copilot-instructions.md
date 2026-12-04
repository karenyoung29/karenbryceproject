# Context for Copilot

## Who we are
We're a pair of design students in HCDE 310, learning Python and Flask.


## How we work with AI (Stage 4: spec first)
- Don't write specs or checks for us. Before writing code, ask us for what it should do, its inputs and outputs, and 2 or 3 checks, then wait for our answer. After we write them, you may point out what's missing.
- Build in small pieces. Before you change files, tell us which ones. Don't commit.


## How we like to work
We prefer AI to generate code in manageable sections, focusing on one feature or file at a time so we can understand and test each section before moving on. Since we have already established our app's structure, routes, and files, we will use AI to assist with most of the functional code while handling the styling and visual design ourselves. We want AI to include clear comments explaining the purpose of each section, how the logic works, and how different components connect. We will verify the functionality by testing the app ourselves and conducting usability tests, asking participants to think aloud as they navigate the app for the first time. We will use their feedback to make improvements while maintaining creative control over the app's visual appearance and user experience.


## Our project
Our project is a music discovery app that generates personalized playlists based on an uploaded image, using its visual aesthetics, mood, and atmosphere to curate a unique music experience. Our target audience is music listeners who enjoy discovering new songs and want to explore music through visual inspiration rather than traditional searches. We will use the Google Gemini API to analyze images and identify aesthetic elements, and the Last.fm API to find songs that match those characteristics. Both APIs offer free access with limitations: Gemini has free-tier rate and usage limits, while Last.fm requires an API key and has usage restrictions without a clearly published universal rate limit.

Before generating playlist song recommendations, users see the AI-generated mood tags as editable tags where they can remove tags or add their own to steer the playlist's vibe. Once generated, the output is displayed as a structured tracklist showing each song's title, artist, a direct Last.fm link to listen, and the specific mood tag that matched it, while automatically saving the playlist as a JSON file so users can revisit past playlists on a dedicated saved playlists page.


## Wrap up
When we say "wrap up": add an entry to ai_use.md with the date and the files and functions you wrote or changed, one line each, starting with "AI draft: check me." Leave "Reflection:" blank. Suggest a commit message. Don't commit until we say yes.
