import os
import httpx
import json
OPENAI_KEY = os.getenv("OPENAI_API_KEY")

async def query_openai(prompt: str) -> str:
    """Query OpenAI Chat Completions API (gpt-4 or gpt-3.5-turbo). Returns text response.""\        "
    if not OPENAI_KEY:
        # If key is not present, return a helpful placeholder response.
        return ("[OpenAI API key not set] I would answer this using an LLM if you set OPENAI_API_KEY.\n" 
                "Prompt I would send: " + prompt)
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {OPENAI_KEY}", "Content-Type": "application/json"}
    body = {
        "model": os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2,
        "max_tokens": 300
    }
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(url, headers=headers, json=body)
        resp.raise_for_status()
        data = resp.json()
        # Extract assistant reply
        return data.get("choices", [])[0].get("message", {}).get("content", "")
