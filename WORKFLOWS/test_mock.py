import os
from analyze import analyze_and_draft
from notion_dump import push_to_notion
from dotenv import load_dotenv

load_dotenv(".env")

MOCK_TRANSCRIPT = """
In this video, we're talking about productivity. The secret to being 10x more productive isn't about working more hours, it's about focus. 
First, you need to eliminate distractions. Turn off your phone and notifications. 
Second, use the 2-minute rule: if it takes less than 2 minutes, do it now. 
Third, prioritize your one big task for the day before doing anything else. 
This is the core of the 10x productivity system.
"""

def verify_pipeline():
    print("--- Starting Mock Verification ---")
    print("\n[Step 1] Analyzing Mock Transcript...")
    drafts = analyze_and_draft(MOCK_TRANSCRIPT)
    
    print(f"\nAI Analysis Complete.")
    print(f"Pillar: {drafts.get('pillar')}")
    
    print("\n[Step 2] Pushing Mock Data to Notion...")
    page_id = push_to_notion("MOCK TEST: 10x Productivity", "https://youtube.com/mock-test", drafts)
    
    if page_id:
        print(f"\nVerification SUCCESSFUL! Page created: {page_id}")
    else:
        print("\nVerification FAILED during Notion push.")

if __name__ == "__main__":
    verify_pipeline()
