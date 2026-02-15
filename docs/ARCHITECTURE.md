# MCP Server Template - Architecture

## Overview

This template implements a **Model Context Protocol (MCP) server** using **Hexagonal Architecture** (Ports & Adapters pattern) in Python 3.12 with FastAPI.

## Hexagonal Architecture

### Layers

```
┌─────────────────────────────────────────────────────┐
│                   Adapters Layer                     │
│  ┌─────────────────┐         ┌──────────────────┐  │
│  │   Controllers   │         │  Tools/Resources │  │
│  │  (Input Port)   │         │  (Output Port)   │  │
│  └────────┬────────┘         └────────┬─────────┘  │
│           │                           │             │
│           └───────────┬───────────────┘             │
│                       │                             │
├───────────────────────┼─────────────────────────────┤
│                   Domain Layer                      │
│            (Business Logic - Pure)                  │
│  ┌─────────────────────────────────────────────┐   │
│  │  Services:                                  │   │
│  │  - MCPToolRegistry                          │   │
│  │  - MCPResourceRegistry                      │   │
│  │  - MCPHandlerService                        │   │
│  └─────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────┐   │
│  │  Models:                                    │   │
│  │  - Tool, Resource (Pydantic DTOs)           │   │
│  │  - MCPResponse, MCPError                    │   │
│  │  - Domain Exceptions                        │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

### Domain Layer (src/domain/)

**Pure business logic - NO external dependencies**

- **Models (`domain/models/`)**: Pydantic DTOs, domain exceptions
  - `mcp_tool.py`: Tool, ToolSchema, ToolInvocation
  - `mcp_resource.py`: Resource, ResourceRequest
  - `mcp_response.py`: MCPResponse, MCPError
  - `exceptions.py`: MCPException, ToolNotFoundException, etc.

- **Services (`domain/services/`)**: Orchestration logic, registries
  - `mcp_tool_registry.py`: In-memory tool registry
  - `mcp_resource_registry.py`: In-memory resource registry
  - `mcp_handler_service.py`: Tool/resource execution orchestration

- **Utils (`domain/utils/`)**: Pure helper functions

**Key principle**: Domain layer has ZERO imports from FastAPI, HTTP libraries, or databases. It's pure Python business logic.

### Adapters Layer (src/adapters/)

**External system interfaces**

- **Controllers (`adapters/controllers/`)**: HTTP REST endpoints (Input Port)
  - `health_controller.py`: Health and readiness checks
  - `mcp_controller.py`: MCP protocol endpoints

- **Tools (`adapters/tools/`)**: MCP tool and resource implementations
  - `example_tools.py`: GET_CURRENT_TIME_TOOL, ADD_NUMBERS_TOOL
  - `example_resources.py`: PROJECT_INFO_RESOURCE

**Adapters can depend on domain**, but domain NEVER depends on adapters.

## Dependency Injection

Uses `dependency-injector` library with the following patterns:

### Container Configuration

```python
class Container(containers.DeclarativeContainer):
    # Singleton: For registries (shared state)
    tool_registry = providers.Singleton(MCPToolRegistry)
    resource_registry = providers.Singleton(MCPResourceRegistry)

    # Factory: For handler service (stateless, new instance per request)
    mcp_handler = providers.Factory(
        MCPHandlerService,
        tool_registry=tool_registry,
        resource_registry=resource_registry
    )
```

### Wiring

Controllers receive dependencies via `@inject` decorator + `Depends(Provide[Container.service])`:

```python
@router.get("/mcp/tools")
@inject
async def list_tools(
    registry: Annotated[MCPToolRegistry, Depends(Provide[Container.tool_registry])]
) -> dict:
    # ...
```

## MCP Protocol

### Tools

Tools are **callable functions** exposed via the MCP server:

1. **Registration**: Tools registered at startup in `containers.py`
2. **Discovery**: `GET /mcp/tools` lists available tools with schemas
3. **Invocation**: `POST /mcp/tools/invoke` executes tool with JSON Schema validation

**Tool lifecycle**:
```
User Request → ToolInvocation DTO → JSON Schema Validation → Handler Execution → MCPResponse
```

### Resources

Resources are **data sources** (files, APIs, databases) exposed via URIs:

1. **Registration**: Resources registered at startup
2. **Discovery**: `GET /mcp/resources` lists available resources
3. **Fetch**: `POST /mcp/resources/fetch` retrieves resource content

## Testing Strategy

### Unit Tests (tests/unit/)

- **Domain services tests**: Mock all external dependencies
  - Test registries in isolation
  - Test handler service with mocked tools
  - Verify exception handling

- **Controller tests**: Use `TestClient`, override container providers
  - Test HTTP endpoints
  - Verify request/response marshalling
  - Test error cases

### Test Organization

Tests mirror the `src/` structure:

```
tests/unit/
├── domain/
│   └── services/
│       ├── test_mcp_tool_registry.py
│       ├── test_mcp_resource_registry.py
│       └── test_mcp_handler_service.py
└── adapters/
    └── controllers/
        ├── test_health_controller.py
        └── test_mcp_controller.py
```

## Extension Points

See [EXTENDING.md](./EXTENDING.md) for detailed guides on:

- Adding new tools
- Adding new resources
- Integrating external APIs
- Adding persistence (PostgreSQL, etc.)

## References

- **MCP Specification**: Model Context Protocol standard
- **Hexagonal Architecture**: [Alistair Cockburn's Ports & Adapters](https://alistair.cockburn.us/hexagonal-architecture/)
- **Dependency Injection**: [python-dependency-injector docs](https://python-dependency-injector.ets-labs.org/)
- **Pydantic v2**: [Pydantic documentation](https://docs.pydantic.dev/)
