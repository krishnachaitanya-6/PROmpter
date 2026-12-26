"""PROmpter HTTP interface: a thin adapter over ``pipeline.generate``."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import pipeline


app = FastAPI(
    title="PROmpter API",
    description="AI-powered prompt engineering system",
    version="1.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class PromptRequest(BaseModel):
    text: str


@app.get("/")
def home():
    return {"message": "PROmpter API is running"}


@app.post("/generate")
async def generate(request: PromptRequest):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Input cannot be empty")

    try:
        return await pipeline.generate(request.text)
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=(
                "Could not generate the prompt. Check that Ollama is "
                "running locally with the qwen2.5:3b model pulled, then "
                "try again."
            ),
        ) from error
