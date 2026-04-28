from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

from app.core.logging import configure_logging
from app.agent.agentic_executor import AgenticExecutor
from app.registry.tool_registry import ToolRegistry
from app.agent.mcp_tool_adapter import MCPToolAdapter

load_dotenv()

configure_logging()
import logging

logger = logging.getLogger("cohortpulse")

app = FastAPI()

# Initialize core components
registry = ToolRegistry()
agentic_executor = AgenticExecutor(registry)

# REGISTER TOOLS HERE
registry.register(MCPToolAdapter("submission_reviewer_tool"))
registry.register(MCPToolAdapter("feedback_generator_tool"))
registry.register(MCPToolAdapter("memory_manager_tool"))
registry.register(MCPToolAdapter("analytics_tool"))
registry.register(MCPToolAdapter("learning_planner_tool"))
registry.register(MCPToolAdapter("rag_retrieval_tool"))
registry.register(MCPToolAdapter("communication_tool"))
registry.register(MCPToolAdapter("engagement_monitor_tool"))

class UserRequest(BaseModel):
    goal: str
    data: dict = {}
    mode: str = "agentic"  # "agentic" or "legacy"

@app.post("/run-agent")
def run_agent(request: UserRequest):
    input_data = dict(request.data or {})
    input_data.setdefault("goal", request.goal)
    input_data.setdefault("timestamp", datetime.now(timezone.utc).isoformat())

    logger.info("Goal received: %s", request.goal)
    logger.info("Mode: %s", request.mode)

    # Use agentic executor (LLM decides at each step)
    result = agentic_executor.execute_agentic_flow(request.goal, input_data)

    return {
        "mode": "agentic",
        "goal": request.goal,
        "result": result
    }