"""Core application module for ChangeFlow."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from changeflow.api.v1.change_requests import router as change_requests_router


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="ChangeFlow — Change Request Management System",
        description="Python 3.14/FastAPI/PostgreSQL based change request management system",
        version="0.1.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    app.include_router(change_requests_router, prefix="/api/v1", tags=["change-requests"])
    
    return app
