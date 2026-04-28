class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register(self, tool):
        print(f"[registry] Registered: {tool.name}")
        self.tools[tool.name] = tool

    def get_tool(self, name):
        return self.tools.get(name)

    def list_tools(self):
        return list(self.tools.keys())