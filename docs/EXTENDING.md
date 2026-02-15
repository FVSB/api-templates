# Extending the MCP Server

This guide shows how to extend the MCP server template with new tools, resources, and advanced features.

## Table of Contents

1. [Adding a New Tool](#adding-a-new-tool)
2. [Adding a New Resource](#adding-a-new-resource)
3. [Integrating External APIs](#integrating-external-apis)
4. [Adding Database Persistence (PostgreSQL/ORM)](#adding-database-persistence-postgresqlorm)
5. [Custom Validators](#custom-validators)

---

## Adding a New Tool

### Step 1: Define Tool Handler

Create a new file in `src/adapters/tools/` or add to existing file:

```python
# src/adapters/tools/my_tools.py
from src.domain.models.mcp_tool import Tool, ToolSchema

async def my_custom_tool_handler(params: dict) -> dict:
    """
    Your tool logic here

    Parameters:
        params: Validated parameters from ToolInvocation

    Returns:
        Dict with tool execution results
    """
    input_value = params.get("input_param")
    # Your business logic
    result = process_something(input_value)

    return {"result": result, "status": "success"}

MY_CUSTOM_TOOL = Tool(
    name="my_custom_tool",
    description="Does something useful with the input",
    input_schema=ToolSchema(
        properties={
            "input_param": {
                "type": "string",
                "description": "The input parameter",
                "minLength": 1
            },
            "optional_param": {
                "type": "number",
                "description": "Optional numeric parameter",
                "default": 10
            }
        },
        required=["input_param"]
    ),
    handler=my_custom_tool_handler,
    metadata={"version": "1.0", "tags": ["custom", "example"]}
)
```

### Step 2: Register Tool in Container

Edit `src/containers.py`:

```python
from src.adapters.tools.my_tools import MY_CUSTOM_TOOL

def initialize_tools_and_resources(container: Container) -> None:
    # Existing registrations
    container.tool_registry().register(GET_CURRENT_TIME_TOOL)
    container.tool_registry().register(ADD_NUMBERS_TOOL)

    # Add your tool
    container.tool_registry().register(MY_CUSTOM_TOOL)

    # Resources...
```

### Step 3: Write Tests

```python
# tests/unit/adapters/tools/test_my_tools.py
import pytest
from src.adapters.tools.my_tools import my_custom_tool_handler

@pytest.mark.asyncio
async def test_my_custom_tool():
    result = await my_custom_tool_handler({"input_param": "test", "optional_param": 20})
    assert result["status"] == "success"
    assert "result" in result
```

### Step 4: Verify

```bash
# Run tests
poe test

# Start server
poe run

# Test via API
curl http://localhost:8080/mcp/tools
# Should include your new tool

curl -X POST http://localhost:8080/mcp/tools/invoke \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "my_custom_tool", "parameters": {"input_param": "hello"}}'
```

---

## Adding a New Resource

Resources provide data (files, API responses, computed content) via URIs.

### Step 1: Define Resource Provider

```python
# src/adapters/tools/my_resources.py
from src.domain.models.mcp_resource import Resource

async def my_resource_provider(uri: str) -> str:
    """
    Fetch resource content based on URI

    Parameters:
        uri: The requested resource URI (e.g., "config://database")

    Returns:
        Resource content as string
    """
    # Parse URI and fetch content
    if uri == "config://database":
        return "host=localhost\nport=5432\ndb=mydb"
    else:
        return "Resource not found"

MY_CONFIG_RESOURCE = Resource(
    uri_pattern="config://database",
    mime_type="text/plain",
    description="Database configuration parameters",
    content_provider=my_resource_provider,
    metadata={"source": "config_system"}
)
```

### Step 2: Register Resource

```python
# src/containers.py
from src.adapters.tools.my_resources import MY_CONFIG_RESOURCE

def initialize_tools_and_resources(container: Container) -> None:
    # Tools...

    # Resources
    container.resource_registry().register(PROJECT_INFO_RESOURCE)
    container.resource_registry().register(MY_CONFIG_RESOURCE)  # Add this
```

### Step 3: Test Resource

```bash
curl -X POST http://localhost:8080/mcp/resources/fetch \
  -H "Content-Type: application/json" \
  -d '{"uri": "config://database"}'
```

---

## Integrating External APIs

When tools need to call external APIs, create an adapter in `src/adapters/client/`.

### Step 1: Create HTTP Client Adapter

```python
# src/adapters/client/weather_api_client.py
import httpx
from typing import Any

class WeatherAPIClient:
    """Client for external weather API"""

    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.api_key = api_key
        self.client = httpx.AsyncClient(timeout=30.0)

    async def get_weather(self, city: str) -> dict[str, Any]:
        """Fetch weather for a city"""
        response = await self.client.get(
            f"{self.base_url}/weather",
            params={"city": city, "apikey": self.api_key}
        )
        response.raise_for_status()
        return response.json()

    async def close(self):
        """Cleanup client resources"""
        await self.client.aclose()
```

### Step 2: Register Client in Container

```python
# src/containers.py
import os
from src.adapters.client.weather_api_client import WeatherAPIClient

class Container(containers.DeclarativeContainer):
    # ... existing config

    # Singleton HTTP client
    weather_client = providers.Singleton(
        WeatherAPIClient,
        base_url=os.getenv("WEATHER_API_URL", "https://api.weather.com"),
        api_key=os.getenv("WEATHER_API_KEY", "")
    )
```

### Step 3: Use Client in Tool Handler

```python
# src/adapters/tools/weather_tools.py
from src.adapters.client.weather_api_client import WeatherAPIClient
from src.domain.models.mcp_tool import Tool, ToolSchema

async def get_weather_handler(params: dict, weather_client: WeatherAPIClient) -> dict:
    """Handler that uses external API client"""
    city = params["city"]
    weather_data = await weather_client.get_weather(city)

    return {
        "city": city,
        "temperature": weather_data.get("temp"),
        "conditions": weather_data.get("conditions")
    }

# Note: You'll need to inject the client when creating the tool
# See container.py for dependency injection patterns
```

---

## Adding Database Persistence (PostgreSQL/ORM)

**Note**: This template uses **in-memory registries** by default for simplicity. Add database persistence only if your use case requires it.

### When to Add a Database

- Storing tool execution history
- Persisting tool/resource definitions dynamically
- User-specific data or sessions
- Audit trails

### Option 1: Raw SQL with psycopg2 (Recommended for Simple Cases)

#### Step 1: Add Dependencies

```toml
# pyproject.toml
dependencies = [
    # ... existing
    "psycopg2-binary>=2.9.10",
]
```

#### Step 2: Create Repository Adapter

```python
# src/adapters/repositories/postgres_repository.py
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager

class PostgresRepository:
    """Base repository for PostgreSQL operations"""

    def __init__(self, dsn: str):
        self.dsn = dsn

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = psycopg2.connect(self.dsn, cursor_factory=RealDictCursor)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def execute_query(self, query: str, params: dict = None) -> list[dict]:
        """Execute SELECT query and return results"""
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params or {})
                return cursor.fetchall()

    def execute_command(self, command: str, params: dict = None) -> None:
        """Execute INSERT/UPDATE/DELETE command"""
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(command, params or {})
```

#### Step 3: Create Tool History Repository

```python
# src/adapters/repositories/tool_history_repository.py
from datetime import datetime
from src.adapters.repositories.postgres_repository import PostgresRepository

class ToolHistoryRepository(PostgresRepository):
    """Repository for storing tool execution history"""

    def save_execution(self, tool_name: str, parameters: dict, result: dict) -> None:
        """Save tool execution to database"""
        query = """
            INSERT INTO tool_executions (tool_name, parameters, result, executed_at)
            VALUES (%(tool_name)s, %(parameters)s, %(result)s, %(executed_at)s)
        """
        self.execute_command(query, {
            "tool_name": tool_name,
            "parameters": parameters,
            "result": result,
            "executed_at": datetime.now()
        })

    def get_history(self, tool_name: str, limit: int = 10) -> list[dict]:
        """Retrieve execution history for a tool"""
        query = """
            SELECT tool_name, parameters, result, executed_at
            FROM tool_executions
            WHERE tool_name = %(tool_name)s
            ORDER BY executed_at DESC
            LIMIT %(limit)s
        """
        return self.execute_query(query, {"tool_name": tool_name, "limit": limit})
```

#### Step 4: Register in Container

```python
# src/containers.py
import os
from src.adapters.repositories.tool_history_repository import ToolHistoryRepository

class Container(containers.DeclarativeContainer):
    # ... existing

    # Singleton database repository
    tool_history_repo = providers.Singleton(
        ToolHistoryRepository,
        dsn=os.getenv("DATABASE_URL", "postgresql://user:pass@localhost:5432/mcp_db")
    )
```

#### Step 5: Add to docker-compose.yml (Optional)

```yaml
services:
  mcp-server:
    # ... existing config
    depends_on:
      - postgres
    environment:
      - DATABASE_URL=postgresql://postgres:mysecret@postgres:5432/mcp_db

  postgres:
    image: postgres:16-alpine
    container_name: mcp-postgres
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=mysecret
      - POSTGRES_DB=mcp_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### Option 2: Using an ORM (SQLAlchemy)

For more complex data models, consider SQLAlchemy:

#### Step 1: Add Dependencies

```toml
dependencies = [
    # ... existing
    "sqlalchemy>=2.0.0",
    "psycopg2-binary>=2.9.10",
]
```

#### Step 2: Define ORM Models

```python
# src/adapters/repositories/models.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class ToolExecution(Base):
    """ORM model for tool execution history"""
    __tablename__ = "tool_executions"

    id = Column(Integer, primary_key=True)
    tool_name = Column(String(255), nullable=False, index=True)
    parameters = Column(JSON, nullable=False)
    result = Column(JSON, nullable=False)
    executed_at = Column(DateTime, default=datetime.now, nullable=False)
```

#### Step 3: Create Repository with ORM

```python
# src/adapters/repositories/orm_tool_history_repository.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from src.adapters.repositories.models import ToolExecution, Base

class ORMToolHistoryRepository:
    """ORM-based repository for tool history"""

    def __init__(self, database_url: str):
        self.engine = create_engine(database_url)
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine)

    def save_execution(self, tool_name: str, parameters: dict, result: dict) -> None:
        """Save execution using ORM"""
        with self.SessionLocal() as session:
            execution = ToolExecution(
                tool_name=tool_name,
                parameters=parameters,
                result=result
            )
            session.add(execution)
            session.commit()

    def get_history(self, tool_name: str, limit: int = 10) -> list[dict]:
        """Get history using ORM"""
        with self.SessionLocal() as session:
            executions = session.query(ToolExecution).filter_by(
                tool_name=tool_name
            ).order_by(
                ToolExecution.executed_at.desc()
            ).limit(limit).all()

            return [
                {
                    "tool_name": ex.tool_name,
                    "parameters": ex.parameters,
                    "result": ex.result,
                    "executed_at": ex.executed_at.isoformat()
                }
                for ex in executions
            ]
```

### Testing with Database

```python
# tests/unit/adapters/repositories/test_tool_history_repository.py
import pytest
from src.adapters.repositories.tool_history_repository import ToolHistoryRepository

@pytest.fixture
def repo():
    # Use test database
    return ToolHistoryRepository(dsn="postgresql://test:test@localhost:5432/test_db")

def test_save_and_retrieve_execution(repo):
    repo.save_execution(
        tool_name="test_tool",
        parameters={"param": "value"},
        result={"result": "success"}
    )

    history = repo.get_history("test_tool")
    assert len(history) > 0
    assert history[0]["tool_name"] == "test_tool"
```

---

## Custom Validators

Add custom validation logic to tool parameters:

```python
# src/domain/utils/validators.py
from src.domain.models.exceptions import ToolValidationException

def validate_email(email: str) -> None:
    """Validate email format"""
    if "@" not in email:
        raise ToolValidationException("email_tool", ["Invalid email format"])

# Use in tool handler
async def send_email_handler(params: dict) -> dict:
    validate_email(params["to"])
    # Send email logic
    return {"status": "sent"}
```

---

## Best Practices

1. **Keep domain pure**: Never import FastAPI, psycopg2, or httpx in domain layer
2. **Use dependency injection**: Register all external dependencies (DB, HTTP clients) in Container
3. **Test adapters in isolation**: Mock all external services in unit tests
4. **Document tool schemas**: Use detailed JSON Schema with descriptions and examples
5. **Handle errors gracefully**: Return MCPResponse with proper error codes
6. **Version your APIs**: Use metadata field to track tool/resource versions

---

For more details on the architecture, see [ARCHITECTURE.md](./ARCHITECTURE.md).
