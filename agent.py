
import os
import json
import urllib.request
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

PLATFORMS = {
    "Facebook": """
Write a friendly Facebook post.
Use a strong opening, natural language and a clear download invitation.
Include the Google Play link and 3-5 relevant hashtags.
""",
    "Instagram": """
Write an engaging Instagram caption.
Use short paragraphs, an attractive opening and relevant emojis.
Include a download invitation and 5-8 relevant hashtags.
Include the Google Play link in the caption.
""",
    "TikTok": """
Create a TikTok content package:
1. A short caption with a strong hook.
2. A 15-second video idea with 3 simple scenes.
3. A short on-screen text suggestion.
4. A call to action and 4-5 hashtags.
Do not claim that a video has been created.
"""
}

def generate_campaign():
    game_list = "\n".join(
        f"- {name}: {url}" for name, url in GAMES
    )

    platform_instructions = "\n".join(
        f"\n{platform}:\n{instructions}"
        for platform, instructions in PLATFORMS.items()
    )

    prompt = f"""
You are a professional mobile game marketing agency.

Create 15 original marketing drafts:
one for each of 5 games on each of 3 platforms.

GAMES:
{game_list}

PLATFORMS:
{platform_instructions}

STRICT RULES:
- Write in natural, professional English.
- Do not invent gameplay features, awards, ratings or player numbers.
- Use only the game name and its official Google Play link.
- Make every draft different.
- Do not write fake reviews or fake testimonials.
- Do not claim that a video or image already exists.
- Keep Facebook and Instagram captions concise.
- Make TikTok ideas practical for a short mobile video.
- Include the correct game's Google Play link.
- Return Markdown with clear headings for each game and platform.
- Return only the finished campaign.
"""

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent?key={API_KEY}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.85,
            "maxOutputTokens": 10000
        }
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["candidates"][0]["content"]["parts"][0]["text"]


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
Total drafts: 15

{campaign}
"""

    filename.write_text(document, encoding="utf-8")

    print(f"Campaign saved: {filename}")


if __name__ == "__main__":
    main()
