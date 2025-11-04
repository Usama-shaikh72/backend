# OpenWeather + LLM FastAPI Agent

This project is a simple FastAPI backend that demonstrates integrating an LLM (OpenAI) with an external API (OpenWeatherMap).

## Features
- `POST /ask` endpoint that accepts JSON `{ "query": "..." }`.
- Decides whether to call OpenWeather (for weather-related queries) or use the LLM alone.
- Returns JSON with `reasoning` and `answer`.
- Simple short-term memory storing the last 5 queries.

## Setup

1. Clone the repo (or extract the zip).
2. Create and activate a Python virtual environment (recommended).
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and fill your API keys:
   - `OPENWEATHER_API_KEY` (https://openweathermap.org/api)
   - `OPENAI_API_KEY` (https://platform.openai.com/)
5. Run the app:
   ```bash
   uvicorn main:app --reload
   ```
6. Example request:
   ```bash
   curl -X POST "http://localhost:8000/ask" -H "Content-Type: application/json" -d '{"query":"What is the weather in Paris today?"}'
   ```

## Design Notes
- The `utils.decide_and_respond` function contains the decision logic. It attempts to extract city names and weather terms. If detected, it calls OpenWeather; on failure, it falls back to the LLM.
- `openai_client.py` encapsulates OpenAI calls. If `OPENAI_API_KEY` is not set, friendly placeholder text is returned instead of failing silently.
- The project is intentionally small and straightforward so you can extend it (add LangChain, more tools, speech, caching, etc.).

## Important
- This is a sample project for local testing. Do not commit your real API keys to a public repo.
