import pytest
from app.tools.feedback_generator import FeedbackGeneratorTool

def test_feedback_generator_rule_based_fallback():
    """Test the rule-based fallback generation of feedback based on scores."""
    tool = FeedbackGeneratorTool()
    
    # Temporarily force LLM to appear unavailable
    original_availability = tool.llm.is_available
    tool.llm.is_available = lambda: False
    
    try:
        # Test High Performer
        result_high = tool.run({
            "student_id": "test_user", 
            "score": 85,
            "feedback": "Great job",
            "content": "Valid code"
        })
        assert result_high["feedback_method"] == "rule_based"
        assert "advanced concepts" in result_high["suggestion"]
        
        # Test Moderate Performer
        result_mod = tool.run({
            "student_id": "test_user", 
            "score": 70,
            "feedback": "Okay job",
            "content": "Valid code"
        })
        assert "improve clarity" in result_mod["suggestion"]
        
        # Test At Risk
        result_low = tool.run({
            "student_id": "test_user", 
            "score": 40,
            "feedback": "Poor job",
            "content": "Valid code"
        })
        assert "fundamentals" in result_low["suggestion"]
        
    finally:
        tool.llm.is_available = original_availability
