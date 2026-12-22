from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from espncricinfo.player import Player
from espncricinfo.match import Match
import requests
from bs4 import BeautifulSoup
import re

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
            raw_item = str(item)
            guid_tag = item.find("guid")
            guid_text = guid_tag.get_text(strip=True) if guid_tag else ""

            id_match = re.search(r"(\d{6,})", guid_text) or re.search(r"(\d{6,})", raw_item)
            match_id = id_match.group(1) if id_match else ""

            matches.append({
                "id": match_id,
                "title": title,
                "status": "Live / Recent",
                "url": guid_text if guid_text.startswith("http") else f"https://www.espncricinfo.com/matches/engine/match/{match_id}.html" if match_id else ""
            })

        return {"count": len(matches), "matches": matches[:25]}
    except Exception as e:
        return {"error": str(e), "matches": []}

@app.get("/scorecard/{match_id}")
def get_scorecard(match_id: int):
    try:
        m = Match(match_id)
        return {
            "id": match_id,
            "description": getattr(m, "description", ""),
            "status": getattr(m, "status", ""),
            "result": getattr(m, "result", ""),
            "toss_decision": getattr(m, "toss_decision", ""),
            "team_1": getattr(m, "team_1_abbreviation", "") or getattr(m, "team_1", ""),
            "team_2": getattr(m, "team_2_abbreviation", "") or getattr(m, "team_2", ""),
            "innings": getattr(m, "innings", []),
            "current_summary": getattr(m, "current_summary", ""),
            "url": f"https://www.espncricinfo.com/matches/engine/match/{match_id}.html"
        }
    except Exception as e:
        return {
            "id": match_id,
            "error": str(e),
            "url": f"https://www.espncricinfo.com/matches/engine/match/{match_id}.html"
        }
