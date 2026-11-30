I am picking the function save_playlist().
### What it does
The function sits on the JSON box and second to last box of the diagram. It defines a playlist, and saves it by calling the other functions to load, change, and finally save the new playlist to the end of the playlists.json file. 
### What happens if 
If the input is empty, then an error is outputted for not having any mood tags or image (create_playlists runs first and it has to get past that to get to save_playlists). If there is an API error, this is caught in an earlier route of get_playlists_songs which will put an error message saying there was an issue with Last.fm if fewer than five songs are returned. If the JSON file doesn't exist yet, then this is checked with load_playlist and write_playlist adding to an empty list and then making a playlists json file. 

### Small Change
A small change that I could make would be to add a variable to count how many songs are in the playlist. I could add this after songs after line 554 and make it like len(songs).


### Last commit 
https://github.com/karenyoung29/karenbryceproject/commit/b7906b47ed8ad3453d90a313298bdde695a27e24

### Looking back

What it found that I missed: For security wise, it said that app.run(debug=True) makes it so that anyone who sees the traceback page can run Python on my server. It also said that message=f"Something broke the request: {e}" shows the raw error to the user. It also says that lines errors come back with HTTP status 200. I think what went wrong with this was that I didn't double check little UI stuff right after the AI was done. Our project did have the same kind of problem, but I fixed it. When saving playlists, it just said saved playlist to and then put the raw json file name. However, I combined it to just make the playlists get saved into one json file instead of having multiple individual files.