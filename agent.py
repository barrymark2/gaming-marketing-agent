
import os
import json
import time
import urllib.request
import urllib.error
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

GAMES = [
    ("AntiBore", "https://play.google.com/store/apps/details?id=com.design.antibore"),
    ("GeniCrown", "https://play.google.com/store/apps/details?id=com.ggrup.genicrown"),
    ("Back To Your Arms", "https://play.google.com/store/apps/details?id=com.design.catgame"),
    ("TheTreasure", "https://play.google.com/store/apps/details?id=com.design.thetreasure"),
    ("AppleDrop", "https://play.google.com/store/apps/details?id=com.design.apple"),
]

def generate_campaign():
    games = "\n".join(f"- {name}: {url}" for name, url in GAMES)

    prompt = f"""
Create 15 original English marketing drafts.

Games:
{games}

For EACH game create:
1. Facebook post with hashtags and download link.
2. Instagram caption with emojis, hashtags and download link.
3. TikTok caption, 15-second video idea in 3 scenes,
   on-screen text and call to action.

Rules:
- Natural professional English.
- Do not invent game features or statistics.
- Use the correct download link for each game.
- Every post must be different.
- No fake reviews or testimonials.
- Return Markdown only.
"""

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent?key={API_KEY}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.8,
            "maxOutputTokens": 8192
        }
    }

    data = json.dumps(payload).encode("utf-8")

    for attempt in range(6):
        request = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                result = json.loads(response.read().decode("utf-8"))

            text = result["candidates"][0]["content"]["parts"][0]["text"]

            if len(text.strip()) < 100:
                raise RuntimeError("Gemini returned an incomplete campaign.")

            return text

        except urllib.error.HTTPError as error:
            details = error.read().decode("utf-8", errors="replace")

            if error.code not in (408, 429, 500, 502, 503, 504):
                raise RuntimeError(
                    f"Gemini HTTP {error.code}: {details}"
                )

            if attempt == 5:
                raise RuntimeError(
                    f"Gemini failed after retries: HTTP {error.code}: {details}"
                )

            wait = 2 ** (attempt + 1)
            print(f"HTTP {error.code}: retry {attempt + 1}/5 in {wait}s")
            time.sleep(wait)


def main():
    print("NEW AGENT VERSION 2 - STARTED")
    print("Generating 15 marketing drafts...")

    campaign = generate_campaign()

    today = datetime.now(
        ZoneInfo("Asia/Baghdad")
    ).strftime("%Y-%m-%d")

    folder = Path("content")
    folder.mkdir(exist_ok=True)

    filename = folder / f"{today}.md"

    document = f"""# Gaming Marketing Campaign
Date: {today}
Games: 5
Platforms: Facebook, Instagram, TikTok
Expected drafts: 15

{campaign}
"""

    filename.write_text(document, encoding="utf-8")

    print(f"SUCCESS: Campaign saved to {filename}")


if __name__ == "__main__":
    main()
