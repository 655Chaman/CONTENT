import os
import sys
from dotenv import load_dotenv

# Add current dir to path just in case
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import analyze

def test_fallback():
    load_dotenv()
    
    # Invalidate Gemini API keys to force fallback
    print("Temporarily invalidating GEMINI_API_KEYS in analyze module for testing...")
    analyze.GEMINI_API_KEYS = "INVALID_KEY_FOR_TESTING"
    
    analyze_and_draft = analyze.analyze_and_draft
    
    print("\nDEMO: Running analyze_and_draft with fallback...")
    test_transcript = "This is a video about building a personal brand through consistent content creation on LinkedIn and Twitter. It focuses on authenticity and daily habits."
    
    result = analyze_and_draft(test_transcript)
    
    print("\n--- RESULT ---")
    print(f"Pillar: {result.get('pillar')}")
    print(f"Short Form: {result.get('short_form')[:200]}...") # truncate for display
    
    if result.get("pillar") != "Error":
        print("\n✅ Fallback API call seems to have worked!")
    else:
        print("\n❌ Fallback API failed or something went wrong.")

if __name__ == "__main__":
    test_fallback()
