"""Standalone FastAPI app for PDP v2 MVP."""

from __future__ import annotations

from fastapi import FastAPI

from .api import router


def create_app() -> FastAPI:
    app = FastAPI(
        title="PDP v2 MVP",
        version="0.1.0",
        description="Productive Dialogue Protocol v2 MVP with runnable validation.",
    )
    app.include_router(router)

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok", "service": "pdp-v2-mvp"}

    return app


app = create_app()
