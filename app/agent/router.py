class ToolRouter:
    def __init__(self, executor):
        self.executor = executor

    def run_pipeline(self, tool_sequence, input_data):
        data = input_data
        trace = []

        for tool_name in tool_sequence:
            result = self.executor.execute(tool_name, data)

            trace.append(
                {
                    "tool": tool_name,
                    "input_keys": sorted(list((data or {}).keys())),
                    "output_keys": sorted(list((result or {}).keys())),
                }
            )

            if "error" in result:
                return {"error": result["error"], "trace": trace}

            data = result  # chaining output → next input

        if isinstance(data, dict):
            return {**data, "trace": trace}
        return {"result": data, "trace": trace}