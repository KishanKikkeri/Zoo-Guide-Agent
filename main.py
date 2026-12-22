import logging
import os
from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from zoo_guide.guide import lookup_zoo, research_species

app = FastAPI(title="Zoo Guide Agent")
log = logging.getLogger("uvicorn.error")


class Query(BaseModel):
    query: str = Field(min_length=1, max_length=300, pattern=r"\S")
    language: Literal["auto", "en", "hi"] = "auto"
    research: bool = False


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query")
async def query(body: Query):
    result = lookup_zoo(body.query, body.language)
    if body.research and result["found"]:
        result["research"] = await research_species(body.query)
    log.info("guide lookup found=%s references=%d", result["found"], len(result["references"]))
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
