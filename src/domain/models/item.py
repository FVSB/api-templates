"""Item domain models"""
from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ItemBase(BaseModel):
    """Base item model"""

    name: str = Field(..., title="Item Name", min_length=1, max_length=255)
    description: str | None = Field(None, title="Description", max_length=1000)
    price: float = Field(..., title="Price", gt=0)
    is_active: bool = Field(default=True, title="Is Active")


class ItemCreate(ItemBase):
    """Item creation DTO"""

    pass


class ItemUpdate(BaseModel):
    """Item update DTO - all fields optional"""

    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)
    price: float | None = Field(None, gt=0)
    is_active: bool | None = None


class Item(ItemBase):
    """Item with database fields"""

    id: UUID = Field(default_factory=uuid4, title="Item ID")
    created_at: datetime = Field(default_factory=datetime.now, title="Created At")
    updated_at: datetime = Field(default_factory=datetime.now, title="Updated At")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "550e8400-e29b-41d4-a716-446655440000",
                    "name": "Example Item",
                    "description": "This is an example item",
                    "price": 99.99,
                    "is_active": True,
                    "created_at": "2024-01-01T00:00:00",
                    "updated_at": "2024-01-01T00:00:00"
                }
            ]
        }
    }


class ItemListResponse(BaseModel):
    """Paginated list of items"""

    items: list[Item] = Field(..., title="Items")
    total: int = Field(..., title="Total Count")
    offset: int = Field(..., title="Offset")
    limit: int = Field(..., title="Limit")
