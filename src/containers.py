"""Dependency Injection Container"""
from dependency_injector import containers, providers
from dotenv import load_dotenv

from src.domain.services.item_service import ItemService


class Container(containers.DeclarativeContainer):
    """IoC container for service dependencies"""

    load_dotenv()

    # Wiring configuration - connect controllers
    wiring_config = containers.WiringConfiguration(
        modules=[
            "src.adapters.controllers.item_controller",
            "src.adapters.controllers.health_controller"
        ]
    )

    # Singleton for item service (shared state for this template)
    # In production, you'd use a database repository instead
    item_service = providers.Singleton(ItemService)
