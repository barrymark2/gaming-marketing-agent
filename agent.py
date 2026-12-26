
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

PLATFORMS = ["Facebook", "Instagram", "TikTok"]

def generate_campaign():
    games = "\n".join(f"{n}: {u}" for n, u in GAMES)

    prompt = f"""
Create 15 original English marketing drafts.
Five games, three platforms each.

Games:
{games}

Platforms: Facebook, Instagram, TikTok.

For every game create:
### Game name
#### Facebook
A natural post, download link and 3-5 hashtags.
#### Instagram
An engaging caption, emojis, download link and hashtags.
#### TikTok
A short caption, 15-second video idea in 3 scenes,
on-screen text, CTA and hashtags.

Rules:
- Do not invent game features, awards or statistics.
- Make all posts different and human-sounding.
- Use the correct Google Play link for each game.
- Do not create fake reviews or testimonials.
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

            return result["candidates"][0]["content"]["parts"][0]["text"]

        except urllib.error.HTTPError as error:
            details = error.read().decode("utf-8", errors="replace")
            if error.code not in (408, 429, 500, 502, 503, 504):
                raise RuntimeError(
                    f"Gemini API error {error.code}: {details}"
                )

            if attempt == 5:
                raise RuntimeError(
                    f"Gemini unavailable after 6 attempts: {details}"
                )

            wait = 2 ** (attempt + 1)
            print(f"Gemini error {error.code}. Retrying in {wait}s...")
            time.sleep(wait)

    raise RuntimeError("Campaign generation failed.")


def main():
    today = datetime.now(ZoneInfo("Asia/Baghdad"))
    date_text = today.strftime("%Y-%m-%d")

    print("Generating 15 marketing drafts...")

    campaign = generate_campaign()

    folder = Path("content")
    folder.mkdir(exist_ok=True)

    filename = folder / f"{date_text}.md"

    document = f"""# Gaming Marketing Campaign
Date: {date_text}

Platforms: Facebook, Instagram, TikTok
Games: 5
Expected drafts: 15

{campaign}
"""

    filename.write_text(document, encoding="utf-8")
    print(f"Campaign saved: {filename}")


if __name__ == "__main__":
    main()
