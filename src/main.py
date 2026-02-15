"""FastAPI application factory"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.adapters.controllers import health_controller, item_controller
from src.containers import Container


def create_app() -> FastAPI:
    """Factory function to create FastAPI app with DI container"""
    container = Container()

    app = FastAPI(
        title="Service Template",
        version="0.1.0",
        description="FastAPI microservice template with hexagonal architecture",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    # Attach container to app for testing overrides
    app.container = container

    # CORS middleware (configure according to environment)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure per environment
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health_controller.router)
    app.include_router(item_controller.router)

    return app


app = create_app()
