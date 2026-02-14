# debug_keys.py
import os
from dotenv import load_dotenv

# 1. Force reload the .env file
load_dotenv(override=True)

key = os.getenv("SERPER_API_KEY")

if key:
    print(f"✅ SUCCESS: Found key starting with: {key[:5]}...")
    # Optional: Test the key manually to see if it's active
    import requests
    response = requests.post(
        "https://google.serper.dev/search",
        headers={"X-API-KEY": key, "Content-Type": "application/json"},
        json={"q": "apple"}
    )
    if response.status_code == 200:
        print("✅ API TEST: The key works! Serper is happy.")
    else:
        print(f"❌ API TEST FAILED: {response.status_code} - {response.text}")
else:
    print("❌ ERROR: No 'SERPER_API_KEY' found. Check your .env file location.")