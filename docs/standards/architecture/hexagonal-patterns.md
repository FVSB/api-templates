# Hexagonal Architecture Patterns

## Structure

```
app/
├── domain/           # Business logic - NO external dependencies
│   ├── models/       # DTOs (Pydantic), domain exceptions
│   ├── services/     # Business logic orchestration
│   └── utils/        # Pure helper functions
└── adapters/         # External system interfaces
    ├── controllers/  # HTTP REST endpoints (Input Port)
    ├── repositories/ # Database access (Output Port)
    └── client/       # External API clients (Output Port)
```

## Domain Layer Rules

**Models (`domain/models/`):**
- Inherit from Pydantic `BaseModel`
- Use `Field(...)` with title/description/examples
- NO business logic — pure data holders
- Domain exceptions inherit from `Exception`

**Services (`domain/services/`):**
- Receive dependencies via constructor injection
- NO direct imports of repositories/clients
- Return domain models, raise domain exceptions
- Orchestrate business logic using injected adapters

## Adapter Layer Rules

**Controllers (`adapters/controllers/`):**
- Use `@inject` decorator
- Receive services via `Annotated[Service, Depends(Provide[Container.service])]`
- Handle HTTP marshalling only (request → DTO → service → response)
- Catch domain exceptions, convert to HTTP status codes

**Repositories (`adapters/repositories/`):**
- Accept domain models, return domain models
- Raw SQL with `psycopg2.sql` composition (NO ORM)
- Use `RealDictCursor` for dict results
- Handle database-specific logic only

**Clients (`adapters/client/`):**
- Use httpx for HTTP calls
- Accept domain models, return domain models
- Transform external API responses to domain DTOs
- Raise domain exceptions on errors

## Dependency Injection

**Container (`containers.py`):**
- Singleton for DB connections, HTTP clients
- Factory for services (new instance per request)
- Wiring via `WiringConfiguration(modules=["app.adapters.controllers.*"])`

**Example:**
```python
class Container(containers.DeclarativeContainer):
    config = {...}

    db = providers.Singleton(PostgresRepository, dsn=...)
    client = providers.Singleton(ExampleClient, url=...)
    service = providers.Factory(ExampleService, db=db, client=client)
```

## Testing Patterns

- **Unit tests (domain/services/):** Mock all adapters using `MagicMock`
- **Controller tests:** Use `TestClient`, override container dependencies
- **Repository tests:** Mock `psycopg2.connect`, verify SQL execution
