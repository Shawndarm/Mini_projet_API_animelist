from fastapi import FastAPI
from pydantic import BaseModel
import httpx
import random


app = FastAPI(
    title="My Anime Recommendation API",
    description="Une API qui recommende à son utilisateur un anime selon ses préférences",
)  # mon instance de FastAPI


# Fonction pour aller chercher les animés populaires via Jikan API
async def get_popular_anime():
    url = "https://api.jikan.moe/v4/top/anime"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        data = response.json()
        return data["data"]


# Endpoint pour avoir un animé recommandé au hasard parmi les populaires
@app.get("/recommend")
async def recommend_anime():
    anime_list = await get_popular_anime()
    anime = random.choice(anime_list)
    return {
        "title": anime["title"],
        "url": anime["url"],
        "score": anime.get("score"),
        "synopsis": anime.get("synopsis"),
        "image": anime["images"]["jpg"]["large_image_url"],
    }


# Endpoint pour avoir un anime selon le genre choisi---
@app.get("/recommend/{genre}")
async def recommend_by_genre(genre: str) -> dict:
    """Retourne un anime d'un genre spécifique (ex: action, romance, horror)."""
    url = f"https://api.jikan.moe/v4/anime?q=&genres={genre}"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        data = response.json()
        if not data["data"]:
            return {"message": "Genre non trouvé."}
        anime = random.choice(data["data"])
        return {
            "title": anime["title"],
            "url": anime["url"],
            "synopsis": anime.get("synopsis"),
            "score": anime.get("score"),
            "image": anime["images"]["jpg"]["large_image_url"],
        }


# Endpoint pour suggérer un anime


class AnimeSuggestion(BaseModel):
    title: str
    reason: str
    recommended_by: str
    your_note: float


suggestions: list[dict] = []  # Liste pour sauvegarder les suggestions


@app.post("/suggest")
async def suggest_anime(suggestion: AnimeSuggestion) -> dict:
    suggestions.append(suggestion.dict())

    return {
        "message": "Merci pour ta recommandation !",
        "nombre_total_suggestions": len(suggestions),
        "ta_suggestion": suggestion.dict(),
    }
