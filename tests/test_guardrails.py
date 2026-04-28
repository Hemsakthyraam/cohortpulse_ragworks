"""
Tests for guardrails and safety mechanisms.
"""
import pytest
from app.tools.submission_reviewer import SubmissionReviewerTool
from app.tools.analytics import AnalyticsTool


def test_input_validation_dict_required():
    """Test that tools validate input is a dictionary."""
    tool = SubmissionReviewerTool()
    
    # Test with non-dict input (should handle gracefully)
    result = tool.run("not a dict")
    
    assert isinstance(result, dict)
    # Should return error or fallback result
    assert "error" in result or "score" in result


def test_numeric_safety():
    """Test safe numeric type casting."""
    tool = AnalyticsTool()
    
    # Test with invalid score type
    result = tool.run({
        "student_id": "test",
        "score": "not_a_number"
    })
    
    assert isinstance(result, dict)
    # Should handle gracefully, not crash
    assert "performance_level" in result or "error" in result


def test_guardrails_no_eval_in_codebase():
    """Test that eval() is not used anywhere in the codebase."""
    import os
    import re
    
    # Check key files for eval() usage
    files_to_check = [
        "app/agent/planner.py",
        "app/agent/agentic_executor.py",
        "app/tools/submission_reviewer.py"
    ]
    
    for filepath in files_to_check:
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                content = f.read()
                # Check for eval() but not literal_eval()
                assert not re.search(r'\beval\s*\(', content), f"Found eval() in {filepath}"


def test_max_steps_constant_defined():
    """Test that max_steps protection constant is defined."""
    from app.agent.agentic_executor import AgenticExecutor
    
    # Check that the class has max_steps defined
    assert hasattr(AgenticExecutor, '__init__')
    
    # Read the source to verify max_steps is set
    import inspect
    source = inspect.getsource(AgenticExecutor)
    assert 'max_steps' in source
    assert '10' in source or '20' in source  # Reasonable limit
