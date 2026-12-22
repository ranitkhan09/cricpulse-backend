from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from espncricinfo.player import Player

app = FastAPI()

# Lets your CricPulse Global app/APK call this server without being blocked
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "CricPulse backend is live!"}

@app.get("/player/{player_id}")
def get_player(player_id: int):
    # Pulls directly from ESPN's core JSON API (works for domestic players too)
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
