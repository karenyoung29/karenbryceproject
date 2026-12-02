# Testing with people
the 3 people from your audience who tried it (how they're in your audience, not their names), what you asked them to do, what you saw, and one change you made because of it.
We plan to test our app with three University of Washington students who regularly listen to music and enjoy discovering new songs.
- UW student who frequently listens to music
- UW student interested in aesthetics and mood boards
- UW student who enjoys creating playlists
We will reach out to these students through text messages and schedule in-person usability testing sessions during the week of November 30, 2026. During testing, we will observe how easily they can upload an image, adjust the AI-generated mood tags, and generate a playlist that matches their intended aesthetic.
# Run check
who outside your team ran it on their own computer from your README, where they got stuck, and what you fixed. The teaching team will run it the same way.
# Tests
your 4+ checks with pass/fail; the pytest tests are in test_app.py
Code Success Criteria:
- When a user uploads an image, the Gemini API successfully analyzes it and generates at least 3 relevant mood or aesthetic tags.
- The Last.fm API retrieves at least 5 song recommendations based on the selected mood tags, displaying each song's title and artist.
- When users edit or remove AI-generated mood tags, the app updates the song recommendations to reflect their changes.
People Success Criteria:
- At least 2 out of 3 users can upload an inspiration image and generate a playlist within 2 minutes without assistance.
- At least 2 out of 3 users feel that the recommended songs match the mood or aesthetic of their uploaded image.
- At least 2 out of 3 users can successfully adjust the AI-generated mood tags to improve their playlist recommendations without assistance.