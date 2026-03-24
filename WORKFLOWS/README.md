# Zero-Cost Content System

This is a complete python-based content repurposing pipeline that takes a YouTube video URL and generates engaging text and scripts for 0 rupees.

## Workflow
1. **Fetch**: Uses `yt-dlp` to download the audio track of the given video. Unlisted videos work if you provide the exact URL.
2. **Transcribe**: Uses `openai-whisper` running locally (100% free) to generate a text transcript of the audio.
3. **Analyze**: Uses the `Google Gemini 1.5 Flash API` (has a massive free tier) to categorize the transcript into one of your 4 content pillars, and drafts 3 pieces of content: Short Form Script, Text Post, and a Long Form Video Script.
4. **Dump**: Uses the `notion-client` to insert a new row in your Notion Database with all generated drafts.

## Setup Instructions

### 1. Configure the Environment
Copy the example environment file and add your keys:
```bash
cp .env.example .env
```

Open `.env` and fill in:
- `GEMINI_API_KEY`: Get a free key from Google AI Studio.
- `NOTION_API_KEY`: Create a free internal integration in your Notion workspace.
- `NOTION_DATABASE_ID`: The ID of the database you want to push to. Ensure the Integration has access to this database.
- `CONTENT_PILLARS`: Change to your 4 content pillars.

### 2. Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the Pipeline
Once configured, simply run:
```bash
python main.py --url "https://youtu.be/your_video_id"
```
Wait a couple of minutes, and you'll see the outputs generated and pushed to your Notion database automatically!

### 4. (Optional) Auto-Sync for Unlisted Videos
If you want the system to automatically process new unlisted videos from your channel:

1. Go to the [Google Cloud Console](https://console.cloud.google.com/) and create a new project.
2. Enable the **YouTube Data API v3**.
3. Create OAuth 2.0 Client ID credentials (Desktop app) and download the JSON file.
4. Rename the downloaded file to `client_secret.json` and place it in this project folder.
5. Run the auto-sync script:
```bash
python auto_sync.py
```
*The first time you run this, a browser window will open asking you to log into your YouTube account and grant permission. It will save a `token.json` file. From then on, you can run this script to automatically fetch and process any new unlisted or private videos you upload!*
