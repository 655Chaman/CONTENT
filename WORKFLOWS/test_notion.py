import os
from notion_client import Client
from dotenv import load_dotenv

# Explicitly load the local .env file
load_dotenv(".env")

NOTION_API_KEY = os.getenv("NOTION_API_KEY", "").strip()
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID", "").strip()

print(f"Token Loaded Length: {len(NOTION_API_KEY)}")
print(f"Token Starts with: {NOTION_API_KEY[:4]}")
print(f"DB ID Loaded: {NOTION_DATABASE_ID}")

def inspect():
    try:
        notion = Client(auth=NOTION_API_KEY)
        db = notion.databases.retrieve(database_id=NOTION_DATABASE_ID)
        print("\n--- Database Properties Found ---")
        for prop_name, prop_data in db.get("properties", {}).items():
            print(f"- {prop_name} ({prop_data['type']})")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect()
