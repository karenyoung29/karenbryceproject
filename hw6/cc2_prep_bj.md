I am picking the function save_playlist().
The function sits on the JSON box and second to last box of the diagram. It defines a playlist, and saves it by calling the other functions to load, change, and finally save the new playlist to the end of the playlists.json file. 

If the input is empty, then an error is outputted for not having any mood tags or image (create_playlists runs first and it has to get past that to get to save_playlists). If there is an API error, this is caught in an earlier route of get_playlists_songs which will put an error message saying there was an issue with Last.fm if fewer than five songs are returned. If the JSON file doesn't exist yet, then this is checked with load_playlist and write_playlist adding to an empty list and then making a playlists json file. 

A small change that I could make would be to add a variable to count how many songs are in the playlist. I could add this after songs after line 554 and make it like len(songs).