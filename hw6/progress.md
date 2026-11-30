A user can upload an image and receive a playlist curating to that image vibes

## Flow Screenshots ##
![flow1](<flow1.png>)
![flow2](<flow2.png>)
![flow3](<flow3.png>)
![flow4](<flow4.png>)
![flow5](<flow5.png>)

## Flow Diagram ##
![user flow](<userflowdiagram.jpeg>)

## What Works ##
What works now is the user can upload their image, the Gemini API analyzes the image and returns the AI generated mood tags, the user can edit the mood tags, and get their playlist. They can also see their playlists that are saved.

## What's Left ##
Prioritized
- Interface Design
- Small tweaks (better error messages, UI feedback, letting users choose to save playlist or not)
- Make button feedback better

## Design Decision ##
A design decision we chose to go with was that when a user clicks 'x' on a tag, it just deletes it. In P2 we had it so that the tags would just be unselected, but now it gets deleted. This clears clutter for the users and makes it simpler to distinguish wanted versus unwanted tags.

## Test Plan ##
We will conduct three in-person usability testing sessions between November 30 and December 4, 2026 (completing all testing before December 4, 2026 EOD so we have time to fix bugs and refine the interface before the final project deadline). The three people will be students that we know and reach out to who fit our target audience. Each session will last approximately 15–20 minutes on campus using a laptop running the web application.

1. Preparation & Setup
- Verify that both GeminiKey and LastFmKey are active in key.env
- The Flask server runs cleanly
- Sample JPG/PNG images (under 10 MB) are available in case a participant does not have an image ready on their device.

Facilitator roles: The team member conducting the test will moderate the session and read prompts without giving hints and record observations such as clicks/hesitations/user thought processes.

2. Session Procedure (15–20 Minutes per Participant)
Introduction & Consent: Welcome the participant, confirm they fit our target audience criteria, and clarify that we are evaluating the application rather than their personal performance. Ask them to think aloud as they use the interface.

Task 1 - Unassisted Image-to-Playlist Flow:

Prompt: "Choose an inspiration image that represents a mood or aesthetic you like, analyze it to generate mood tags, and create a playlist from it."

What we measure: 
- Start timing when the participant begins selecting an image and stop when the playlist renders. 
- Observe any hesitations
- Verify that Gemini returns at least 3 tags and Last.fm displays at least 5 songs with titles and artists.

Task 2 - Tag Customization & Playlist Regeneration:

Prompt: "Adjust the mood tags by removing at least one AI-generated tag or adding one of your own, then update your playlist."

What we measure: 
- Observe whether the participant understands how to remove/add tags (up to the 6-tag limit) and clicks Make playlist again to refresh the song list
- Verify that the recommended songs update to reflect the revised tags.

Task 3 - Saved Playlists & Post-Test Debrief:

Prompt: "Open your saved playlists page to confirm your playlist was stored, then share your thoughts on how well the songs fit your image."

Questions:
- Do the recommended songs match the mood or aesthetic of the image you uploaded?
- Which step (uploading an image, editing tags, or reviewing songs) felt confusing, slow, or restrictive?
- What would make the playlist recommendations feel more accurate?

3. Evaluation & Iteration Before December 4
After all three sessions conclude by December 4, 2026 EOD, we will review our observation logs against every Code Success Criterion and People Success Criterion. Any failures (such as unclear error states when tags return fewer than 5 Last.fm tracks, confusion around regenerating after editing tags, or UI friction on step transitions) will be prioritized and resolved in code prior to final submission.
