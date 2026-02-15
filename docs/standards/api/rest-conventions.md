# REST API Conventions

## Endpoint Patterns

**CRUD Operations:**
- `POST /resources` — Create
- `GET /resources/{id}` — Read single
- `GET /resources` — List all (with pagination)
- `PUT /resources/{id}` — Update (full replacement)
- `PATCH /resources/{id}` — Partial update
- `DELETE /resources/{id}` — Delete

## Request/Response Models

**All DTOs use Pydantic BaseModel:**
```python
class ResourceCreateDto(BaseModel):
    name: str = Field(..., title="Resource Name", min_length=1, max_length=100)
    description: str | None = Field(None, title="Description")

class ResourceResponseDto(BaseModel):
    id: str = Field(..., title="Resource ID")
    name: str
    created_at: datetime
```

## Status Codes

- `200 OK` — Successful GET, PUT, PATCH
- `201 Created` — Successful POST (include `Location` header)
- `204 No Content` — Successful DELETE
- `400 Bad Request` — Validation error
- `404 Not Found` — Resource doesn't exist
- `409 Conflict` — Unique constraint violation
- `500 Internal Server Error` — Unexpected errors

## Error Responses

Use FastAPI's `HTTPException`:
```python
from fastapi import HTTPException, status

raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail=f"Resource {id} not found"
)
```

## Pagination

**Query params:**
- `limit` (default: 20, max: 100)
- `offset` (default: 0)

**Response envelope:**
```json
{
  "items": [...],
  "total": 150,
  "limit": 20,
  "offset": 0
}
```

## Router Tags

Group endpoints by domain:
```python
router = APIRouter(tags=["Resources"], prefix="/api/v1")
```

## Validation

- FastAPI auto-validates request bodies using Pydantic
- For custom validation, use Pydantic `@field_validator`
- Return 400 with validation details on error
