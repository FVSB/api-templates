"""Item service - business logic"""
from uuid import UUID

from src.domain.models.exceptions import NotFoundException
from src.domain.models.item import Item, ItemCreate, ItemUpdate


class ItemService:
    """Service for item business logic - uses in-memory storage for template"""

    def __init__(self):
        self._items: dict[UUID, Item] = {}

    def create_item(self, item_data: ItemCreate) -> Item:
        """Create a new item"""
        item = Item(**item_data.model_dump())
        self._items[item.id] = item
        return item

    def get_item(self, item_id: UUID) -> Item:
        """Get item by ID"""
        item = self._items.get(item_id)
        if not item:
            raise NotFoundException(f"Item with ID {item_id} not found")
        return item

    def list_items(self, offset: int = 0, limit: int = 10, is_active: bool | None = None) -> tuple[list[Item], int]:
        """List items with pagination and optional filtering"""
        items = list(self._items.values())

        # Filter by is_active if specified
        if is_active is not None:
            items = [item for item in items if item.is_active == is_active]

        total = len(items)
        paginated_items = items[offset:offset + limit]

        return paginated_items, total

    def update_item(self, item_id: UUID, item_data: ItemUpdate) -> Item:
        """Update an existing item"""
        item = self.get_item(item_id)

        # Update only provided fields
        update_data = item_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(item, field, value)

        return item

    def delete_item(self, item_id: UUID) -> None:
        """Delete an item"""
        if item_id not in self._items:
            raise NotFoundException(f"Item with ID {item_id} not found")
        del self._items[item_id]
