"""Tests for MCP Tool Registry"""
import pytest

from src.domain.models.exceptions import ToolNotFoundException
from src.domain.models.mcp_tool import Tool, ToolSchema
from src.domain.services.mcp_tool_registry import MCPToolRegistry


@pytest.fixture
def sample_tool():
    """Create a sample tool for testing"""
    async def dummy_handler(params: dict):
        return {"result": "ok"}

    return Tool(
        name="sample_tool",
        description="A sample tool for testing",
        input_schema=ToolSchema(
            properties={"input": {"type": "string"}},
            required=["input"]
        ),
        handler=dummy_handler
    )


def test_register_tool(sample_tool):
    """Test tool registration"""
    registry = MCPToolRegistry()
    registry.register(sample_tool)

    assert registry.exists("sample_tool")
    assert len(registry.list_all()) == 1


def test_get_tool(sample_tool):
    """Test retrieving registered tool"""
    registry = MCPToolRegistry()
    registry.register(sample_tool)

    retrieved = registry.get("sample_tool")
    assert retrieved.name == "sample_tool"
    assert retrieved.description == "A sample tool for testing"


def test_get_nonexistent_tool():
    """Test error when getting nonexistent tool"""
    registry = MCPToolRegistry()

    with pytest.raises(ToolNotFoundException) as exc_info:
        registry.get("nonexistent")

    assert "nonexistent" in str(exc_info.value)


def test_list_all_tools(sample_tool):
    """Test listing all registered tools"""
    registry = MCPToolRegistry()

    assert len(registry.list_all()) == 0

    registry.register(sample_tool)
    assert len(registry.list_all()) == 1

    # Register another tool
    async def another_handler(params: dict):
        return {}

    another_tool = Tool(
        name="another_tool",
        description="Another tool",
        input_schema=ToolSchema(properties={}, required=[]),
        handler=another_handler
    )
    registry.register(another_tool)

    assert len(registry.list_all()) == 2
