import logging
import json
from typing import Any, Dict, List

# Configure basic logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

class AgentLogger:
    """
    Custom logger for the CohortPulse AI Agent.
    Handles standard application logging as well as specific 
    demo-friendly visual output for the agentic execution flow.
    """
    
    def __init__(self, name: str = "CohortPulse"):
        self.logger = logging.getLogger(name)

    def info(self, msg: str):
        """Log an informational message."""
        self.logger.info(msg)

    def warning(self, msg: str):
        """Log a warning message."""
        self.logger.warning(msg)

    def error(self, msg: str):
        """Log an error message."""
        self.logger.error(msg)

    def log_plan(self, plan: List[str]):
        """
        Log the selected plan in a visually distinct way 
        specifically requested for presentation/demonstration.
        """
        print("\n" + "="*40)
        print("Planner Output:")
        for tool in plan:
            print(f"→ {tool}")
        print("="*40 + "\n")
        
        # Also log to standard output
        self.logger.info(f"Generated Tool Execution Plan: {plan}")

    def log_tool_start(self, tool_name: str, inputs: Dict[str, Any]):
        """Log the start of a tool's execution."""
        self.logger.info(f"Executing Tool: [{tool_name}]")
        self.logger.debug(f"Input Data: {json.dumps(inputs, default=str)}")

    def log_tool_end(self, tool_name: str, outputs: Dict[str, Any]):
        """Log the completion of a tool's execution."""
        self.logger.info(f"Completed Tool: [{tool_name}]")
        self.logger.debug(f"Output Data: {json.dumps(outputs, default=str)}")

# Singleton instance for global use
agent_logger = AgentLogger()
