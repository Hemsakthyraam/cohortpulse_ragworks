import asyncio
import json
import threading
from typing import Any, Dict, Optional, Set, Tuple

from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


class MCPStdioClient:
    """
    Minimal MCP client that connects to a stdio MCP server subprocess.

    This is what companies typically mean by "plug-in MCP server": the agent
    connects over MCP transport instead of importing the server code.
    """

    def __init__(self, command: str = "python", args: Optional[list[str]] = None):
        self.command = command
        self.args = args or ["-m", "app.mcp_server"]
        self._ctx: Optional[Tuple[Any, Any]] = None
        self._session: Optional[ClientSession] = None
        self._allowed_keys_cache: Dict[str, Set[str]] = {}

    async def _connect(self) -> ClientSession:
        if self._session:
            return self._session

        params = StdioServerParameters(command=self.command, args=self.args)
        # stdio_client returns an async context manager yielding (read, write)
        ctx = stdio_client(params)
        read, write = await ctx.__aenter__()
        self._ctx = (ctx, (read, write))

        session = ClientSession(read, write)
        await session.__aenter__()
        await session.initialize()
        self._session = session
        return session

    async def close(self) -> None:
        if self._session:
            try:
                await self._session.__aexit__(None, None, None)
            except Exception:
                pass
            self._session = None

        if self._ctx:
            ctx, _rw = self._ctx
            try:
                await ctx.__aexit__(None, None, None)
            except Exception:
                pass
            self._ctx = None

    async def allowed_keys(self, tool_name: str) -> Set[str]:
        if tool_name in self._allowed_keys_cache:
            return self._allowed_keys_cache[tool_name]

        session = await self._connect()
        tools = await session.list_tools()
        for t in tools.tools:
            if t.name == tool_name:
                props = (t.inputSchema or {}).get("properties") or {}
                allowed = set(props.keys())
                self._allowed_keys_cache[tool_name] = allowed
                return allowed

        self._allowed_keys_cache[tool_name] = set()
        return set()

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        session = await self._connect()
        result = await session.call_tool(tool_name, arguments=arguments or {})

        if getattr(result, "isError", False):
            error_text = result.content[0].text if getattr(result, "content", None) else "Unknown tool error"
            return {"error": error_text}

        # MCP CallToolResult.content is typically a list of content blocks.
        # FastMCP returns JSON as text content; parse if possible.
        if getattr(result, "structuredContent", None):
            sc = result.structuredContent
            if isinstance(sc, dict):
                return sc

        content = getattr(result, "content", None) or []
        if content and hasattr(content[0], "text"):
            text = content[0].text
            try:
                parsed = json.loads(text)
                if isinstance(parsed, dict):
                    return parsed
                return {"result": parsed}
            except Exception:
                return {"result": text}

        return {"result": [c.model_dump() if hasattr(c, "model_dump") else str(c) for c in content]}


class _MCPBackgroundRunner:
    """
    Keeps one MCP stdio subprocess + session alive in a dedicated event loop thread.

    This avoids spawning a new server per tool call and keeps the sync agent pipeline
    fast and production-friendly.
    """

    def __init__(self):
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._client = MCPStdioClient()
        self._ready = threading.Event()
        self._thread.start()
        self._ready.wait(timeout=10)

    def _run_loop(self):
        asyncio.set_event_loop(self._loop)

        async def _init():
            await self._client._connect()
            self._ready.set()

        self._loop.create_task(_init())
        self._loop.run_forever()

    def call_tool_sync(self, tool_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        async def _run():
            allowed = await self._client.allowed_keys(tool_name)
            filtered = {k: v for k, v in (payload or {}).items() if k in allowed}
            return await self._client.call_tool(tool_name, filtered)

        fut = asyncio.run_coroutine_threadsafe(_run(), self._loop)
        return fut.result(timeout=30)


_runner: Optional[_MCPBackgroundRunner] = None


def _get_runner() -> _MCPBackgroundRunner:
    global _runner
    if _runner is None:
        _runner = _MCPBackgroundRunner()
    return _runner


def call_mcp_tool_sync(tool_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience sync wrapper for the existing sync agent pipeline.
    """
    return _get_runner().call_tool_sync(tool_name, payload or {})
