"""Tests for MCP Handler Service"""
import pytest
from unittest.mock import AsyncMock

from src.domain.models.mcp_tool import Tool, ToolInvocation, ToolSchema
from src.domain.services.mcp_handler_service import MCPHandlerService
from src.domain.services.mcp_resource_registry import MCPResourceRegistry
from src.domain.services.mcp_tool_registry import MCPToolRegistry


@pytest.mark.asyncio
async def test_invoke_tool_success():
    """Test successful tool invocation"""
    # Setup
    handler_mock = AsyncMock(return_value={"result": "success"})
    tool = Tool(
        name="test_tool",
        description="Test",
        input_schema=ToolSchema(
            properties={"param": {"type": "string"}},
            required=[]
        ),
        handler=handler_mock
    )

    tool_registry = MCPToolRegistry()
    tool_registry.register(tool)
    resource_registry = MCPResourceRegistry()

    service = MCPHandlerService(tool_registry, resource_registry)

    # Execute
    invocation = ToolInvocation(tool_name="test_tool", parameters={"param": "value"})
    response = await service.invoke_tool(invocation)

    # Assert
    assert response.success is True
    assert response.result == {"result": "success"}
    handler_mock.assert_called_once()


@pytest.mark.asyncio
async def test_invoke_nonexistent_tool():
    """Test invoking nonexistent tool returns error"""
    tool_registry = MCPToolRegistry()
    resource_registry = MCPResourceRegistry()
    service = MCPHandlerService(tool_registry, resource_registry)

    invocation = ToolInvocation(tool_name="nonexistent", parameters={})
    response = await service.invoke_tool(invocation)

    assert response.success is False
    assert response.error is not None
    assert response.error.code == "TOOL_NOT_FOUND"


@pytest.mark.asyncio
async def test_invoke_tool_validation_error():
    """Test tool invocation with invalid parameters"""
    handler_mock = AsyncMock()
    tool = Tool(
        name="test_tool",
        description="Test",
        input_schema=ToolSchema(
            properties={"required_param": {"type": "string"}},
            required=["required_param"]
        ),
        handler=handler_mock
    )

    tool_registry = MCPToolRegistry()
    tool_registry.register(tool)
    resource_registry = MCPResourceRegistry()
    service = MCPHandlerService(tool_registry, resource_registry)

    # Invoke with missing required parameter
    invocation = ToolInvocation(tool_name="test_tool", parameters={})
    response = await service.invoke_tool(invocation)

    assert response.success is False
    assert response.error is not None
    assert response.error.code == "VALIDATION_ERROR"
    handler_mock.assert_not_called()
