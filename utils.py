import re
import os
import httpx
from collections import deque
from typing import Tuple
from openai_client import query_openai

OPENWEATHER_KEY = os.getenv("OPENWEATHER_API_KEY")
if not OPENWEATHER_KEY:
    # We'll allow the app to run but OpenWeather calls will fail with clear error.
    pass

WEATHER_PATTERNS = [
    r"weather in (?P<city>[A-Za-z \-]+)",
    r"what'?s the weather in (?P<city>[A-Za-z \-]+)",
    r"what is the weather in (?P<city>[A-Za-z \-]+)",
    r"temperature in (?P<city>[A-Za-z \-]+)",
    r"forecast in (?P<city>[A-Za-z \-]+)",
]

class Memory:
    """Simple in-memory short-term memory storing last N queries."""
    def __init__(self, limit: int = 5):
        self.limit = limit
        self._dq = deque(maxlen=limit)

    def add(self, text: str):
        self._dq.append(text)

    def list(self):
        return list(self._dq)

async def fetch_weather(city: str) -> dict:
    """Call OpenWeatherMap Current Weather API and return parsed result."""
    if not OPENWEATHER_KEY:
        raise RuntimeError("OPENWEATHER_API_KEY not set in environment.")
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "units": "metric", "appid": OPENWEATHER_KEY}
    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        return resp.json()

def extract_city(query: str) -> str | None:
    """Try to extract a city name from the query using regex patterns."""
    q = query.lower()
    for pat in WEATHER_PATTERNS:
        m = re.search(pat, q)
        if m:
            city = m.groupdict().get("city")
            if city:
                return city.strip()
    # fallback: if query ends with a capitalized word, treat as city (best-effort)
    tokens = query.split()
    if len(tokens) >= 2 and tokens[-1][0].isupper():
        return tokens[-1]
    return None

async def decide_and_respond(query: str, memory: Memory) -> Tuple[str, str]:
    """Decide whether to call OpenWeather or use the LLM alone, then return (reasoning, answer)."""
    # Add to short-term memory
    memory.add(query)

    city = extract_city(query)
    needs_weather = False
    if city:
        # If question explicitly asks about weather/temperature/forecast -> use weather API
        lower = query.lower()
        if any(k in lower for k in ['weather', 'temperature', 'forecast', 'rain', 'sunny', 'cloud', 'wind']):
            needs_weather = True

    reasoning_parts = []
    final_answer = ""

    if needs_weather and city:
        reasoning_parts.append(f"Detected a weather question for city '{city}'. Will call OpenWeather API.")
        try:
            data = await fetch_weather(city)
            # Build a human-friendly weather summary
            desc = data.get("weather", [{}])[0].get("description", "no description")
            temp = data.get("main", {}).get("temp")
            feels = data.get("main", {}).get("feels_like")
            humidity = data.get("main", {}).get("humidity")
            wind = data.get("wind", {}).get("speed")
            answer = f"It's {temp}°C (feels like {feels}°C) with {desc} in {data.get('name')}. Humidity {humidity}% and wind {wind} m/s."
            reasoning_parts.append("Fetched live data from OpenWeather and formatted the result.")
            final_answer = answer
        except Exception as e:
            # If external API fails, fall back to LLM to give a helpful response
            reasoning_parts.append(f"OpenWeather API call failed: {e}. Falling back to LLM only.")
            prompt = f"The user asked: \"{query}\". The OpenWeather API call failed with error: {e}. Provide a friendly explanation and suggest what to try next."
            llm_resp = await query_openai(prompt)
            final_answer = llm_resp
    else:
        reasoning_parts.append("No explicit weather pattern detected — will answer using the LLM only.")
        # Provide memory context (last few queries) to the LLM to be more helpful
        mem = memory.list()
        prompt = f"You are an assistant. The user asked: \"{query}\". Recent user queries: {mem}. Provide a concise, factual answer."
        llm_resp = await query_openai(prompt)
        final_answer = llm_resp
        reasoning_parts.append("Used LLM to generate the answer.")

    reasoning = " ".join(reasoning_parts)
    return reasoning, final_answer
