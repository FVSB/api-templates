"""Tests for MCP controller"""
import pytest
from dependency_injector import providers
from fastapi.testclient import TestClient

from src.domain.models.mcp_tool import Tool, ToolSchema
from src.domain.services.mcp_tool_registry import MCPToolRegistry
from src.main import app


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture
def mock_tool_registry():
    """Create mock registry with sample tool"""
    async def dummy_handler(params: dict):
        return {"result": "success"}

    tool = Tool(
        name="test_tool",
        description="Test tool",
        input_schema=ToolSchema(
            properties={"param": {"type": "string"}},
            required=[]
        ),
        handler=dummy_handler
    )

    registry = MCPToolRegistry()
    registry.register(tool)
    return registry


def test_list_tools(client, mock_tool_registry):
    """Test GET /mcp/tools"""
    with app.container.tool_registry.override(providers.Object(mock_tool_registry)):
        response = client.get("/mcp/tools")

    assert response.status_code == 200
    data = response.json()
    assert "tools" in data
    assert len(data["tools"]) == 1
    assert data["tools"][0]["name"] == "test_tool"


def test_invoke_tool(client, mock_tool_registry):
    """Test POST /mcp/tools/invoke"""
    with app.container.tool_registry.override(providers.Object(mock_tool_registry)):
        response = client.post(
            "/mcp/tools/invoke",
            json={"tool_name": "test_tool", "parameters": {"param": "value"}}
        )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["result"] == {"result": "success"}


def test_invoke_nonexistent_tool(client, mock_tool_registry):
    """Test invoking nonexistent tool"""
    with app.container.tool_registry.override(providers.Object(mock_tool_registry)):
        response = client.post(
            "/mcp/tools/invoke",
            json={"tool_name": "nonexistent", "parameters": {}}
        )

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is False
    assert data["error"] is not None
    assert data["error"]["code"] == "TOOL_NOT_FOUND"
