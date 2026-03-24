import os
import json
import subprocess
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/youtube.readonly"]
TOKEN_FILE = "token.json"
PROCESSED_FILE = "processed_videos.json"

def get_authenticated_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # Assumes you have downloaded your client_secret.json from Google Cloud Console
            if not os.path.exists("client_secret.json"):
                print("ERROR: client_secret.json not found! You must create OAuth 2.0 Client IDs in Google Cloud Console and save it here.")
                return None
            flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())
            
    return build("youtube", "v3", credentials=creds)

def get_processed_videos():
    if os.path.exists(PROCESSED_FILE):
        with open(PROCESSED_FILE, "r") as f:
            return json.load(f)
    return []

def save_processed_video(video_id):
    videos = get_processed_videos()
    if video_id not in videos:
        videos.append(video_id)
        with open(PROCESSED_FILE, "w") as f:
            json.dump(videos, f)

def get_latest_uploads(youtube):
    # First, get the 'Uploads' playlist ID for the authenticated user
    request = youtube.channels().list(
        part="contentDetails",
        mine=True
    )
    response = request.execute()
    
    if not response['items']:
        print("No channel found for the authenticated user.")
        return []
        
    uploads_playlist_id = response['items'][0]['contentDetails']['relatedPlaylists']['uploads']
    
    # Next, get the videos in that playlist
    request = youtube.playlistItems().list(
        part="snippet,contentDetails",
        playlistId=uploads_playlist_id,
        maxResults=10  # check the last 10 uploads
    )
    response = request.execute()
    
    return [item['contentDetails']['videoId'] for item in response.get('items', [])]

def check_and_process_new_videos():
    youtube = get_authenticated_service()
    if not youtube:
        return
        
    processed = get_processed_videos()
    latest_vids = get_latest_uploads(youtube)
    
    new_vids = [vid for vid in latest_vids if vid not in processed]
    
    if not new_vids:
        print("No new videos to process.")
        return
        
    print(f"Found {len(new_vids)} new video(s). Processing...")
    
    for vid in reversed(new_vids): # process oldest to newest
        url = f"https://www.youtube.com/watch?v={vid}"
        print(f"\n---> Processing: {url}")
        
        # Run the main pipeline
        try:
            # We call main.py as a subprocess so we don't have to refactor main.py right now
            subprocess.run(["python", "main.py", "--url", url], check=True)
            save_processed_video(vid)
        except subprocess.CalledProcessError as e:
            print(f"Error processing video {vid}: {e}")

if __name__ == "__main__":
    check_and_process_new_videos()
