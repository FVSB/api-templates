# Pydantic Models (DTOs)

## Base Pattern

All DTOs inherit from `BaseModel`:
```python
from pydantic import BaseModel, Field
from datetime import datetime

class ExampleDto(BaseModel):
    """Example data transfer object"""

    id: str = Field(..., title="Unique ID", min_length=1)
    name: str = Field(..., title="Name", min_length=1, max_length=100)
    created_at: datetime = Field(..., title="Creation Timestamp")
    description: str | None = Field(None, title="Optional Description")
```

## Field Definitions

Use `Field(...)` for all fields with metadata:
- `title` — Human-readable name (shows in OpenAPI docs)
- `description` — Detailed explanation
- `examples` — Example values for docs
- Validation: `min_length`, `max_length`, `ge`, `le`, `pattern`

**Required fields:** Use `...` (Ellipsis)
**Optional fields:** Use `None` as default

## Type Hints

Use modern Python 3.12 syntax:
- `str | None` (NOT `Optional[str]`)
- `list[str]` (NOT `List[str]`)
- `dict[str, Any]` (NOT `Dict[str, Any]`)

## Validation

**Custom validators:**
```python
from pydantic import field_validator

class ItemDto(BaseModel):
    email: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("Invalid email")
        return v.lower()
```

## Serialization

**To dict:**
```python
dto.model_dump()  # Python objects
dto.model_dump(mode="json")  # JSON-serializable
```

**To JSON:**
```python
dto.model_dump_json()
```

**From dict:**
```python
ExampleDto(**data)
ExampleDto.model_validate(data)
```

## Naming Conventions

- Request DTOs: `{Resource}CreateDto`, `{Resource}UpdateDto`
- Response DTOs: `{Resource}ResponseDto`, `{Resource}ListResponseDto`
- Internal DTOs: `{Resource}Dto`

**Example:**
```python
class UserCreateDto(BaseModel):
    """Request payload for creating a user"""
    name: str
    email: str

class UserResponseDto(BaseModel):
    """Response payload for user operations"""
    id: str
    name: str
    email: str
    created_at: datetime
```

## OpenAPI Documentation

FastAPI auto-generates OpenAPI from Field metadata:
```python
class ProductDto(BaseModel):
    name: str = Field(
        ...,
        title="Product Name",
        description="The official name of the product",
        examples=["Widget Pro", "Gadget Ultra"]
    )
```
