
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GEMINI_API_KEY", "").strip()

if not api_key:
    print("ERROR: Gemini API key not found.")
    raise SystemExit(1)

try:
    client = genai.Client(api_key=api_key)

    print("\n========== AVAILABLE GEMINI FLASH MODELS ==========\n")

    found = False

    for model in client.models.list():
        name = model.name or ""

        if "flash" in name.lower():
            print(name)
            found = True

    if not found:
        print("No Flash models were listed.")

    print("\n========== CHECK COMPLETE ==========")

except Exception as error:
    print("Model listing failed:", error)
