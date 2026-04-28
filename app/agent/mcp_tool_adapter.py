from app.tools.base_tool import BaseTool
from app.agent.mcp_client import call_mcp_tool_sync


class MCPToolAdapter(BaseTool):
    """
    Adapts an MCP tool (exposed by FastMCP) to the local BaseTool interface.

    This lets the agent plan/route tools exactly the same way, while execution
    happens through the MCP layer (`FastMCP.call_tool`).
    """

    def run(self, input_data: dict) -> dict:
        return call_mcp_tool_sync(self.name, input_data or {})
