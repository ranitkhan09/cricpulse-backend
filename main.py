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
    url = "https://www.cricbuzz.com/cricket-match/live-scores"
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        matches = []

        for card in soup.select(".cb-mtch-lst.cb-col.cb-col-100.cb-tms-itm"):
            title_el = card.select_one("a.text-hvr-underline")
            if not title_el:
                continue
            title = title_el.get_text(strip=True)
            href = title_el.get("href", "")
            match_id = href.split("/")[2] if len(href.split("/")) > 2 else ""

            status_el = card.select_one(".cb-text-live, .cb-text-complete, .cb-text-preview")
            status = status_el.get_text(strip=True) if status_el else "Scheduled"

            scores = [s.get_text(" ", strip=True) for s in card.select(".cb-hmscg-tm-nm, .cb-ovr-flo")]

            matches.append({
                "id": match_id,
                "title": title,
                "status": status,
                "scores_raw": [s for s in scores if s][:4]
            })

        return {"count": len(matches), "matches": matches[:20]}
    except Exception as e:
        return {"error": str(e), "matches": []}
