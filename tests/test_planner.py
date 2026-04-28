"""
Unit tests for the AgentPlanner - validates hybrid LLM + rule-based fallback logic.
"""
import pytest
from unittest.mock import patch, MagicMock
from app.agent.planner import AgentPlanner


@patch('app.agent.planner.get_llm_provider')
def test_planner_fallback_logic(mock_get_llm):
    """Test that the planner correctly falls back to rule-based logic when LLM returns empty."""
    mock_llm = MagicMock()
    mock_llm.is_available.return_value = True
    mock_llm.generate.return_value = ""
    mock_get_llm.return_value = mock_llm

    planner = AgentPlanner()
    available_tools = ["submission_reviewer_tool", "feedback_generator_tool", "communication_tool"]

    # Test submission keyword triggers correct fallback
    plan = planner.plan("evaluate my submission", available_tools)
    assert isinstance(plan, list)
    assert "submission_reviewer_tool" in plan
    assert "communication_tool" in plan

    # Test engagement keyword triggers correct fallback
    plan2 = planner.plan("student is inactive", available_tools)
    assert "communication_tool" in plan2


@patch('app.agent.planner.get_llm_provider')
def test_planner_safe_parsing(mock_get_llm):
    """Test that planner safely parses Python-like list strings using ast.literal_eval, not unsafe eval."""
    mock_llm = MagicMock()
    mock_llm.is_available.return_value = True
    mock_llm.generate.return_value = "['tool1', 'tool2']"
    mock_get_llm.return_value = mock_llm

    planner = AgentPlanner()
    available_tools = ["tool1", "tool2"]

    plan = planner.plan("do something", available_tools)
    assert plan == ["tool1", "tool2"]
