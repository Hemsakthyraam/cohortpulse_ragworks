"""
Integration tests for MCP client-server communication.
"""
import pytest
from app.agent.mcp_tool_adapter import MCPToolAdapter


def test_mcp_tool_adapter_initialization():
    """Test MCP tool adapter initializes correctly."""
    tool = MCPToolAdapter("submission_reviewer_tool")
    
    assert tool.name == "submission_reviewer_tool"
    assert hasattr(tool, 'run')


def test_mcp_tool_adapter_has_run_method():
    """Test MCP tool adapter has run method."""
    tool = MCPToolAdapter("feedback_generator_tool")
    
    assert callable(tool.run)


def test_mcp_tool_adapter_name_attribute():
    """Test MCP tool adapter stores tool name."""
    tool_name = "analytics_tool"
    tool = MCPToolAdapter(tool_name)
    
    assert tool.name == tool_name


def test_mcp_tool_adapter_different_tools():
    """Test MCP tool adapter works with different tool names."""
    tools = [
        "submission_reviewer_tool",
        "feedback_generator_tool",
        "memory_manager_tool",
        "analytics_tool"
    ]
    
    for tool_name in tools:
        tool = MCPToolAdapter(tool_name)
        assert tool.name == tool_name
