# Testing with people
We tested our app with three University of Washington students who regularly listen to music and enjoy discovering new songs.
- UW student who frequently listens to music
- UW student interested in aesthetics and mood boards
- UW student who enjoys creating playlists

We had the testers choose an inspiration image that represents a mood or aesthetic, create mood tags, create a playlist, and view saved playlists. We decided to change the UI to be more retro, cassette themed because our testers said our layout looked very basic and AI generated so we wanted the app to have more personality.


# Run check
Our classmates, Mia and Sarah ran it on their own computer and got stuck when creating their key since the LastFM API switched to a subscription tier the day before and thank you to our professor, Paula Te, for giving us a working key for us to continue testing and running our project.

# Tests 
Code Success Criteria:
- When a user uploads an image, the Gemini API successfully analyzes it and generates at least 3 relevant mood or aesthetic tags. Pass!
- The Last.fm API retrieves at least 5 song recommendations based on the selected mood tags, displaying each song's title and artist. Pass!
- When users edit or remove AI-generated mood tags, the app updates the song recommendations to reflect their changes. Pass!
People Success Criteria:
- At least 2 out of 3 users can upload an inspiration image and generate a playlist within 2 minutes without assistance. Pass!
- At least 2 out of 3 users feel that the recommended songs match the mood or aesthetic of their uploaded image. Pass!
- At least 2 out of 3 users can successfully adjust the AI-generated mood tags to improve their playlist recommendations without assistance. Pass!