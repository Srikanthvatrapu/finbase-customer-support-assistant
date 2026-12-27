
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

print("\n========== GEMINI CONFIGURATION ==========")
print("API key loaded:", bool(API_KEY))
print("Key length:", len(API_KEY))
print("Model:", MODEL)
print("==========================================")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in backend/.env")

try:
    client = genai.Client(api_key=API_KEY)

    response = client.models.generate_content(
        model=MODEL,
        contents="Reply with exactly: FinBase Gemini connection successful."
    )

    print("\n========== GEMINI API TEST ==========")
    print("Status: SUCCESS")
    print("Response:", response.text)
    print("=====================================")

except Exception as error:
    print("\nGEMINI CONNECTION FAILED")
    print("Error type:", type(error).__name__)
    print("Error:", error)
