import pytest
from app.tools.submission_reviewer import SubmissionReviewerTool

def test_submission_reviewer_empty_content():
    """Test that empty content returns a 0 score and specific message."""
    tool = SubmissionReviewerTool()
    
    # Run tool with empty content
    result = tool.run({"student_id": "test_user", "content": ""})
    
    assert result["score"] == 0
    assert result["feedback"] == "No submission provided"
    assert result["student_id"] == "test_user"

def test_submission_reviewer_rule_based_fallback():
    """Test the rule-based fallback when LLM is simulated to fail/not be used."""
    tool = SubmissionReviewerTool()
    
    # Temporarily force LLM to appear unavailable to trigger rule-based logic
    original_availability = tool.llm.is_available
    tool.llm.is_available = lambda: False
    
    try:
        # Test short code submission
        result = tool.run({
            "student_id": "test_user", 
            "content": "print('hello world')",
            "submission_type": "code"
        })
        
        assert "score" in result
        assert result["evaluation_method"] == "rule_based"
        assert result["score"] == 50  # Based on the short length logic
        
    finally:
        # Restore original function
        tool.llm.is_available = original_availability
