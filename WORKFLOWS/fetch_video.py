import os
import sys
import yt_dlp

# Ensure local bin is in PATH for extractor operations
LOCAL_BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin")
os.environ["PATH"] = LOCAL_BIN + os.pathsep + os.environ.get("PATH", "")

def download_audio(url: str, output_dir: str = "downloads") -> str:
    """
    Downloads audio from a YouTube video URL using yt-dlp.
    Returns the path to the downloaded audio file.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print(f"Checking video information: {url}")
    
    # yt-dlp options to download best audio as mp3
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': os.path.join(output_dir, '%(id)s.%(ext)s'),
        'quiet': True,
        'ffmpeg_location': LOCAL_BIN,
        'extractor_args': {
            'youtube': {
                'player_client': ['android', 'ios']
            }
        }
    }

    # First, get the video ID without downloading
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info_dict = ydl.extract_info(url, download=False)
        video_id = info_dict.get('id', None)
        video_title = info_dict.get('title', 'Unknown Title')

    audio_path = os.path.join(output_dir, f"{video_id}.mp3")
    
    # Check if the mp3 already exists (manual override or previous run)
    if os.path.exists(audio_path):
        print(f"Audio already exists for '{video_title}': {audio_path}")
        return audio_path, video_title

    print(f"Downloading and extracting audio...")
    ydl_opts['quiet'] = False # Show progress for actual download
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
        
    print(f"Downloaded and extracted audio to: {audio_path}")
    return audio_path, video_title

if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_url = sys.argv[1]
        download_audio(test_url)
    else:
        print("Usage: python fetch_video.py <YOUTUBE_URL>")
