"""
Submission Reviewer Tool - Evaluates and scores student submissions.
"""
import os
import json
from typing import Dict, Any
from app.tools.base_tool import BaseTool
from app.core.llm_provider import get_llm_provider
from app.core.logger import agent_logger


class SubmissionReviewerTool(BaseTool):
    """
    Evaluates student submissions (text or code) and returns a score
    along with constructive feedback. Uses NVIDIA LLM with a rule-based fallback.
    """
    def __init__(self):
        super().__init__("submission_reviewer_tool")
        self.llm = get_llm_provider()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the submission reviewer tool.
        
        Args:
            input_data (dict): Must contain 'content' and optionally 'submission_type'.
            
        Returns:
            dict: Evaluation results including 'score' and 'feedback'.
        """
        # Input Validation Guardrail
        if not isinstance(input_data, dict):
            agent_logger.warning("SubmissionReviewerTool received non-dict input. Falling back to default.")
            input_data = {}
            
        student_id = input_data.get("student_id", "default_user")
        content = input_data.get("content", "")
        submission_type = input_data.get("submission_type", "text")

        if not content:
            return {
                "student_id": student_id,
                "score": 0,
                "feedback": "No submission provided",
                "submission_type": submission_type,
            }

        # Use LLM for intelligent evaluation
        if self.llm.is_available():
            try:
                return self._llm_evaluate(student_id, content, submission_type)
            except Exception as e:
                agent_logger.error(f"LLM evaluation failed: {e}, falling back to rule-based")
        
        # Fallback to rule-based evaluation
        return self._rule_based_evaluate(student_id, content, submission_type)

    def _llm_evaluate(self, student_id: str, content: str, submission_type: str) -> dict:
        """Use LLM to evaluate submission"""
        word_count = len(content.split())
        line_count = len(content.splitlines())
        
        system_prompt = """You are an expert educational evaluator. Evaluate the student's submission and provide:
1. A score (0-100)
2. Detailed constructive feedback
3. Specific areas for improvement

Be fair, encouraging, and specific. Consider:
- Content quality and depth
- Clarity and organization
- Completeness
- Technical accuracy (for code)

Return ONLY valid JSON with this structure:
{
  "score": <number 0-100>,
  "feedback": "<detailed feedback>",
  "strengths": ["<strength1>", "<strength2>"],
  "improvements": ["<improvement1>", "<improvement2>"]
}"""

        user_prompt = f"""Submission Type: {submission_type}
Word Count: {word_count}
Line Count: {line_count}

Content:
{content[:2000]}  

Evaluate this submission and provide score and feedback."""

        response = self.llm.generate(system_prompt, user_prompt)
        
        if response:
            raw = response.strip().replace("```json", "").replace("```", "").strip()
            result = json.loads(raw)
            
            return {
                "student_id": student_id,
                "score": result.get("score", 70),
                "feedback": result.get("feedback", "Good submission"),
                "strengths": result.get("strengths", []),
                "improvements": result.get("improvements", []),
                "submission_type": submission_type,
                "content": content,
                "metrics": {"word_count": word_count, "line_count": line_count},
                "evaluation_method": "llm",
                "llm_provider": self.llm.provider
            }
        
        return self._rule_based_evaluate(student_id, content, submission_type)

    def _rule_based_evaluate(self, student_id: str, content: str, submission_type: str) -> dict:
        """Fallback rule-based evaluation"""
        word_count = len(content.split())
        line_count = len(content.splitlines())

        if submission_type == "code":
            if line_count >= 60:
                score = 85
                feedback = "Solid amount of implementation. Consider adding edge-case handling and tests."
            elif line_count >= 25:
                score = 70
                feedback = "Good start. Add clearer structure, comments for intent, and handle edge cases."
            else:
                score = 50
                feedback = "Code is too short for a full solution. Expand logic and include key cases."
        else:
            if word_count > 160:
                score = 88
                feedback = "Good detailed submission with strong coverage."
            elif word_count > 80:
                score = 72
                feedback = "Decent submission. Improve clarity and add more supporting explanation/examples."
            else:
                score = 55
                feedback = "Submission is too short. Add more reasoning, examples, and step-by-step explanation."

        return {
            "student_id": student_id,
            "score": score,
            "feedback": feedback,
            "submission_type": submission_type,
            "content": content,
            "metrics": {"word_count": word_count, "line_count": line_count},
            "evaluation_method": "rule_based"
        }