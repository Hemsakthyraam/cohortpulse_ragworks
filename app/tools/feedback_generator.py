"""
Feedback Generator Tool - Creates actionable suggestions for student improvement.
"""
import os
import json
from typing import Dict, Any
from app.tools.base_tool import BaseTool
from app.core.llm_provider import get_llm_provider
from app.core.logger import agent_logger


class FeedbackGeneratorTool(BaseTool):
    """
    Generates personalized feedback, suggestions, and next steps for a student
    based on the score they received from the submission reviewer.
    """
    def __init__(self):
        super().__init__("feedback_generator_tool")
        self.llm = get_llm_provider()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the feedback generator tool.
        
        Args:
            input_data (dict): Must contain 'score', 'feedback', and 'content'.
            
        Returns:
            dict: The generated suggestions and next steps.
        """
        # Input Validation Guardrail
        if not isinstance(input_data, dict):
            agent_logger.warning("FeedbackGeneratorTool received non-dict input. Falling back to default.")
            input_data = {}
            
        student_id = input_data.get("student_id", "default_user")
        
        try:
            score = int(input_data.get("score", 0))
            input_data["score"] = score
        except (ValueError, TypeError):
            input_data["score"] = 0
            
        feedback = input_data.get("feedback", "")
        submission_type = input_data.get("submission_type", "text")
        content = input_data.get("content", "")

        # Use LLM for personalized suggestions
        if self.llm.is_available() and content:
            try:
                return self._llm_generate_feedback(input_data)
            except Exception as e:
                agent_logger.error(f"LLM feedback generation failed: {e}, falling back to rule-based")
        
        # Fallback to rule-based
        return self._rule_based_feedback(input_data)

    def _llm_generate_feedback(self, input_data: dict) -> dict:
        """Use LLM to generate personalized feedback"""
        student_id = input_data.get("student_id", "default_user")
        score = input_data.get("score", 0)
        feedback = input_data.get("feedback", "")
        content = input_data.get("content", "")[:1000]  # Truncate for prompt
        
        system_prompt = """You are an encouraging educational mentor. Based on the submission score and initial feedback, provide:
1. Specific, actionable suggestions for improvement
2. Encouragement tailored to their performance level
3. Next steps they should take

Be supportive, specific, and motivating.

Return ONLY valid JSON:
{
  "suggestion": "<personalized suggestion>",
  "next_steps": ["<step1>", "<step2>", "<step3>"],
  "encouragement": "<encouraging message>"
}"""

        user_prompt = f"""Score: {score}/100
Initial Feedback: {feedback}
Submission Preview: {content}

Generate personalized improvement suggestions."""

        response = self.llm.generate(system_prompt, user_prompt)
        
        if not response:
            return self._rule_based_feedback(input_data)
        
        raw = response.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        
        return {
            **input_data,
            "suggestion": result.get("suggestion", "Keep practicing!"),
            "next_steps": result.get("next_steps", []),
            "encouragement": result.get("encouragement", "You're making progress!"),
            "feedback_method": "llm",
            "llm_provider": self.llm.provider
        }

    def _rule_based_feedback(self, input_data: dict) -> dict:
        """Fallback rule-based feedback"""
        score = input_data.get("score", 0)
        
        if score >= 80:
            suggestion = "You are doing great. Try adding advanced concepts."
        elif score >= 60:
            suggestion = "Good work, but improve clarity and depth."
        else:
            suggestion = "Focus on fundamentals and expand your explanation."

        return {
            **input_data,
            "suggestion": suggestion,
            "feedback_method": "rule_based"
        }