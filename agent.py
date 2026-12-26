
import os
import json
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

GAMES = [
    {
        "name": "AntiBore",
        "url": "https://play.google.com/store/apps/details?id=com.design.antibore"
    },
    {
        "name": "GeniCrown",
        "url": "https://play.google.com/store/apps/details?id=com.ggrup.genicrown"
    },
    {
        "name": "Back To Your Arms",
        "url": "https://play.google.com/store/apps/details?id=com.design.catgame"
    },
    {
        "name": "TheTreasure",
        "url": "https://play.google.com/store/apps/details?id=com.design.thetreasure"
    },
    {
        "name": "AppleDrop",
        "url": "https://play.google.com/store/apps/details?id=com.design.apple"
    }
]

def generate_post(game):
    prompt = f"""
You are a professional mobile game marketing specialist.

Create one original, natural-sounding English social media
marketing post for this Android game:

Game: {game['name']}
Google Play link: {game['url']}

Requirements:
- Sound human, engaging and professional.
- Start with an attractive hook.
- Explain the game without inventing features.
- Include a clear invitation to download.
- Include 4 relevant hashtags.
- Avoid fake claims, fake reviews and exaggerated promises.
- Keep it under 120 words.
- Return only the finished post.
"""

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent?key={API_KEY}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.8}
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=90) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["candidates"][0]["content"]["parts"][0]["text"]


def main():
    today = datetime.now(ZoneInfo("Asia/Baghdad"))
    output = [
        f"# Daily Game Marketing Posts",
        f"Date: {today.strftime('%Y-%m-%d')}",
        "",
        "Generated automatically by Gaming Marketing Agent.",
        ""
    ]

    for game in GAMES:
        print(f"Generating post for {game['name']}...")
        post = generate_post(game)

        output.extend([
            f"## {game['name']}",
            f"Google Play: {game['url']}",
            "",
            post,
            "",
            "---",
            ""
        ])

    folder = Path("content")
    folder.mkdir(exist_ok=True)

    filename = folder / f"{today.strftime('%Y-%m-%d')}.md"
    filename.write_text("\n".join(output), encoding="utf-8")

    print(f"Marketing report saved: {filename}")


if __name__ == "__main__":
    main()
