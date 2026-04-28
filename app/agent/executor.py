class AgentExecutor:
    def __init__(self, registry):
        self.registry = registry

    def execute(self, tool_name, input_data):
        tool = self.registry.get_tool(tool_name)

        if not tool:
            return {"error": f"Tool {tool_name} not found"}

        try:
            return tool.run(input_data)
        except Exception as e:
            return {"error": f"Tool {tool_name} execution failed: {e}"}