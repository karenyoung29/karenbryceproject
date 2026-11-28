## What it does ##
The function: load_image
This function loads in the image that the user uploads to the app. When the image loads, the function checks many attributes of the file such as data (does it have any), file suffix (is it .jpg or .png), size (is it under 10mb) and if the image passes the checks, the function will return a tuple of the bytes, mime type, and name. 

## What happens if ##
Input is empty
- The app will return a message: "The selected image is empty." if there is zero byte
- The app will return a message: "Choose a JPG or PNG image first." if there is no filename
API fails
- This function does not handle the API so it will still work when the API fails
- In terms of the full program:
    - If the key does not exist, it will return: "GeminiKey is missing. Add it to key.env or your environment." or "LastFmKey is missing. Add it to key.env or your environment."
    - If the API fails, it will return a message specific to the failure (listed in the code) and prompt the user on next steps if there is. 
JSON file doesn't exist yet
- The function aslo does not touch any JSON file, so the function will still run when the JSON file does not exist yet
- In terms of the full program: 
    - If there is no JSON file yet, it will create a JSON file.
    - If JSON files are called and there is none, it will have an empty state.

## One small change ##
I would change the error message on lines 367 and 369 from being PNG and JPG specific to be: "The selected file is not a valid image. Select another image." so that users do not see the PNG and JPG specific message and assume each are the only acceptable image type. I would touch the lines with messages for the users to be more specific about what users read.
## The commit ##


## Looking back at HW5 ##