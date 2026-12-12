"""FastAPI entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from app.config import get_settings


class Health(BaseModel):
    status: str
    model: str


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    get_settings()  # Fail at startup, not on the first request, if config is missing.
    yield


app = FastAPI(title="Claude x Tavily API", lifespan=lifespan)


@app.get("/health")
async def health() -> Health:
    return Health(status="ok", model=get_settings().claude_model)
