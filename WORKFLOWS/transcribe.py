import os
import whisper

# Ensure local bin is in PATH for whisper/ffmpeg operations
LOCAL_BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bin")
os.environ["PATH"] = LOCAL_BIN + os.pathsep + os.environ.get("PATH", "")

from typing import Tuple

def transcribe_audio(audio_path: str, output_dir: str = "transcripts", model_size: str = "base", max_duration: int = None) -> Tuple[str, str]:
    """
    Transcribes audio using local OpenAI Whisper.
    Returns a tuple of (transcript_text, transcript_path).
    'max_duration' in seconds (e.g., 1800 for 30 mins).
    """
    # Use absolute paths to avoid confusion
    current_dir = os.path.dirname(os.path.abspath(__file__))
    abs_output_dir = os.path.join(current_dir, output_dir)
    
    if not os.path.exists(abs_output_dir):
        print(f"Creating output directory: {abs_output_dir}")
        os.makedirs(abs_output_dir)

    # Trim if max_duration is set
    target_audio = audio_path
    if max_duration:
        base_name = os.path.splitext(os.path.basename(audio_path))[0]
        trimmed_path = os.path.join(abs_output_dir, f"{base_name}_trimmed.mp3")
        print(f"Trimming audio to first {max_duration} seconds...")
        import subprocess
        ffmpeg_exe = os.path.join(LOCAL_BIN, "ffmpeg")
        cmd = [ffmpeg_exe, "-y", "-i", audio_path, "-t", str(max_duration), "-acodec", "copy", trimmed_path]
        subprocess.run(cmd, check=True, capture_output=True)
        target_audio = trimmed_path
        print(f"Trimmed audio saved to: {trimmed_path}")

    print(f"Loading local Whisper model ({model_size})...")
    model_dir = os.path.join(current_dir, "models")
    os.makedirs(model_dir, exist_ok=True)
    model = whisper.load_model(model_size, download_root=model_dir)
    
    # Ensure target_audio is absolute
    if not os.path.isabs(target_audio):
        target_audio = os.path.join(current_dir, target_audio)

    print(f"Transcribing audio: {target_audio}...")
    result = model.transcribe(target_audio)
    transcript_text = result["text"]
    
    # Save transcript to file
    base_name = os.path.splitext(os.path.basename(audio_path))[0]
    transcript_path = os.path.join(abs_output_dir, f"{base_name}.txt")
    
    print(f"Attempting to save transcript to: {transcript_path}")
    import getpass
    print(f"Current User: {getpass.getuser()} (UID: {os.getuid()})")
    print(f"Directory Permissions: {format(os.stat(abs_output_dir).st_mode & 0o777, '03o')}")

    try:
        with open(transcript_path, "w", encoding="utf-8") as f:
            f.write(transcript_text)
        print(f"Successfully saved transcript to: {transcript_path}")
    except Exception as e:
        print(f"CRITICAL ERROR writing to {transcript_path}: {e}")
        # Try writing to a temp file as a last resort
        import tempfile
        temp_path = os.path.join(tempfile.gettempdir(), f"{base_name}.txt")
        print(f"Attempting fallback to temp path: {temp_path}")
        with open(temp_path, "w", encoding="utf-8") as f:
            f.write(transcript_text)
        transcript_path = temp_path
        print(f"Saved to fallback temp path: {transcript_path}")

    return transcript_text, transcript_path

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        test_audio = sys.argv[1]
        transcribe_audio(test_audio)
    else:
        print("Usage: python transcribe.py <PATH_TO_AUDIO_FILE>")
