from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from espncricinfo.player import Player
import requests
from bs4 import BeautifulSoup

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

@app.get("/")
def home():
    return {"status": "CricPulse backend is live!"}

@app.get("/player/{player_id}")
def get_player(player_id: int):
    p = Player(player_id)
    return {
        "id": player_id,
        "name": p.name,
        "full_name": p.full_name,
        "age": p.age,
        "playing_role": p.playing_role,
        "batting_style": p.batting_style,
        "bowling_style": p.bowling_style,
    }

@app.get("/live")
def get_live_scores():
    url = "https://static.cricinfo.com/rss/livescores.xml"
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        matches = []

        for item in soup.find_all("item"):
            title = item.find("title").get_text(strip=True) if item.find("title") else "Unknown Match"
            link_tag = item.find("link")
            link = link_tag.get_text(strip=True) if link_tag else ""
            desc_tag = item.find("description")
            desc = desc_tag.get_text(strip=True) if desc_tag else "Live / Recent"
            match_id = link.split("/")[-1].replace(".html", "") if link else ""

            matches.append({
                "id": match_id,
                "title": title,
                "status": "Live / Recent",
                "scores_raw": [desc] if desc and desc != title else []
            })

        return {"count": len(matches), "matches": matches[:25]}
    except Exception as e:
        return {"error": str(e), "matches": []}
        
