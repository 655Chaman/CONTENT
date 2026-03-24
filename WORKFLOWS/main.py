import os
import argparse

# Ensure local bin is in PATH globally
LOCAL_BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin")
os.environ["PATH"] = LOCAL_BIN + os.pathsep + os.environ.get("PATH", "")

from fetch_video import download_audio
from transcribe import transcribe_audio
from analyze import analyze_and_draft
from notion_dump import push_to_notion

def main():
    parser = argparse.ArgumentParser(description="Zero-Cost Content System Pipeline")
    parser.add_argument("--url", required=True, help="YouTube Video URL to process")
    parser.add_argument("--duration", type=int, default=None, help="Max duration in seconds to transcribe (default: None for full video)")
    args = parser.parse_args()
    
    print(f"--- Starting Zero-Cost Content System ---")
    print(f"Target URL: {args.url}")
    print(f"Duration Limit: {args.duration if args.duration else 'None'}s")
    
    # 1. Provide the URL and download audio
    print("\n[Step 1] Fetching Audio...")
    audio_path, video_title = download_audio(args.url)
    
    if not audio_path or not os.path.exists(audio_path):
        print("Failed to fetch audio. Exiting.")
        return

    # 2. Transcribe locally with Whisper (Limit to duration for speed)
    print(f"\n[Step 2] Transcribing with local Whisper ({args.duration if args.duration else 'None'}s limit)...")
    transcript_text, transcript_path = transcribe_audio(audio_path, max_duration=args.duration)
    
    if not transcript_text:
        print("Failed to transcribe audio. Exiting.")
        return

    # 3. Analyze and create scripts with LLM (Gemini)
    print("\n[Step 3] Sending to AI for Pillar Categorization and Script Drafting...")
    drafts = analyze_and_draft(transcript_text)
    
    print("\nSummary of Generated Content:")
    print(f"Pillar: {drafts.get('pillar', 'Uncategorized')}")
    print(f"Big Picture: {len(drafts.get('big_picture_summary', ''))} chars")
    chunks = drafts.get('chunks', [])
    print(f"Identified {len(chunks)} fundamental chunks:")
    for i, chunk in enumerate(chunks, 1):
        print(f"  - Chunk {i}: {chunk.get('title', 'Untitled')}")


    # 4. Dump everything into Notion
    print("\n[Step 4] Pushing data to Notion...")
    push_to_notion(video_title, args.url, drafts)
    
    print("\n--- Pipeline Complete! ---")
    print("Check your Notion Database. Your drafts are ready.")

if __name__ == "__main__":
    main()
