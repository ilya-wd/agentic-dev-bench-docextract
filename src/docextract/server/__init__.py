"""Web server for DocExtract."""

from fastapi import FastAPI

from docextract.server.api import router as api_router
from docextract.server.ui import router as ui_router


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="DocExtract API",
        description=(
            "Document extraction service - converts documents to structured data using LLMs"
        ),
        version="0.1.0",
    )

    # Register routers
    app.include_router(api_router)
    app.include_router(ui_router)

    return app
