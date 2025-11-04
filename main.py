from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from utils import decide_and_respond, Memory
import os

app = FastAPI(title="OpenWeather + LLM Agent")
memory = Memory(limit=5)  # short-term memory (last 5 queries)

class AskRequest(BaseModel):
    query: str

@app.post("/ask")
async def ask(payload: AskRequest):
    query = payload.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query must not be empty.")
    reasoning, answer = await decide_and_respond(query, memory)
    return {"reasoning": reasoning, "answer": answer}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
