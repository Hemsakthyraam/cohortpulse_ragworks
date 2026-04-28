"""
Integration test - validates the full agentic pipeline end-to-end.
"""
import pytest
from unittest.mock import patch, MagicMock
from app.agent.agentic_executor import AgenticExecutor
from app.registry.tool_registry import ToolRegistry
from app.tools.submission_reviewer import SubmissionReviewerTool
from app.tools.feedback_generator import FeedbackGeneratorTool
from app.tools.communication import CommunicationTool
from app.tools.memory_manager import MemoryManagerTool
from app.tools.analytics import AnalyticsTool


@patch('app.agent.agentic_executor.get_llm_provider')
def test_full_pipeline_integration(mock_get_llm):
    """
    Test the full agentic pipeline using mocked decisions
    (to avoid live API calls during CI/CD).
    """
    mock_llm = MagicMock()
    mock_llm.is_available.return_value = True
    mock_llm.generate.return_value = ""
    mock_get_llm.return_value = mock_llm

    # Build registry with real tools (they'll use rule-based fallbacks)
    registry = ToolRegistry()
    registry.register(SubmissionReviewerTool())
    registry.register(CommunicationTool())
    registry.register(FeedbackGeneratorTool())
    registry.register(MemoryManagerTool())
    registry.register(AnalyticsTool())

    executor = AgenticExecutor(registry)

    # Mock the decision process so it follows a deterministic path
    step = {"count": 0}

    def mock_decide(context):
        step["count"] += 1
        if step["count"] == 1:
            return {"action": "USE_TOOL", "tool": "submission_reviewer_tool"}
        elif step["count"] == 2:
            return {"action": "USE_TOOL", "tool": "communication_tool"}
        else:
            return {"action": "COMPLETE", "message": "Done with integration test"}

    executor._decide_next_action = mock_decide

    result = executor.execute_agentic_flow(
        goal="Evaluate this python script",
        initial_data={
            "student_id": "test_student",
            "content": "def hello(): print('hi')",
            "submission_type": "code",
        },
    )

    assert "score" in result
    assert "trace" in result
    assert len(result["trace"]) == 2
    assert result["trace"][0]["tool"] == "submission_reviewer_tool"
    assert result["trace"][1]["tool"] == "communication_tool"
    assert result["status"] == "completed"
