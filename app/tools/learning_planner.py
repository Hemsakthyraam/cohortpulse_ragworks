"""
Learning Planner Tool - Creates personalized, step-by-step study plans.
"""
import os
import json
from typing import Dict, Any
from app.tools.base_tool import BaseTool
from app.core.llm_provider import get_llm_provider
from app.core.logger import agent_logger


class LearningPlannerTool(BaseTool):
    """
    Creates a customized learning plan and focus areas based on 
    the student's current performance level, score, and feedback.
    """
    def __init__(self):
        super().__init__("learning_planner_tool")
        self.llm = get_llm_provider()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the learning planner tool.
        
        Args:
            input_data (dict): Must contain 'performance_level' and 'score'.
            
        Returns:
            dict: The generated learning plan array and estimated time.
        """
        # Input Validation Guardrail
        if not isinstance(input_data, dict):
            agent_logger.warning("LearningPlannerTool received non-dict input. Falling back to default.")
            input_data = {}
            
        student_id = input_data.get("student_id", "default_user")
        level = input_data.get("performance_level", "Unknown")
        
        try:
            score = int(input_data.get("score", 0))
            input_data["score"] = score
        except (ValueError, TypeError):
            input_data["score"] = 0
            
        feedback = input_data.get("feedback", "")

        # Use LLM for personalized learning plans
        if self.llm.is_available():
            try:
                return self._llm_create_plan(input_data)
            except Exception as e:
                agent_logger.error(f"LLM plan generation failed: {e}, falling back to rule-based")
        
        # Fallback to rule-based
        return self._rule_based_plan(input_data)

    def _llm_create_plan(self, input_data: dict) -> dict:
        """Use LLM to create personalized learning plan"""
        student_id = input_data.get("student_id", "default_user")
        level = input_data.get("performance_level", "Unknown")
        score = input_data.get("score", 0)
        feedback = input_data.get("feedback", "")
        
        system_prompt = """You are an expert learning advisor. Create a personalized learning plan based on the student's performance level and feedback.

The plan should:
1. Be specific and actionable
2. Match their current skill level
3. Include 3-5 concrete steps
4. Progress from easier to harder tasks
5. Be motivating and achievable

Return ONLY valid JSON:
{
  "learning_plan": ["<step1>", "<step2>", "<step3>"],
  "focus_areas": ["<area1>", "<area2>"],
  "estimated_time": "<time estimate>",
  "difficulty": "<beginner|intermediate|advanced>"
}"""

        user_prompt = f"""Performance Level: {level}
Score: {score}/100
Feedback: {feedback}

Create a personalized learning plan."""

        response = self.llm.generate(system_prompt, user_prompt)
        
        if not response:
            return self._rule_based_plan(input_data)
        
        raw = response.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        
        return {
            **input_data,
            "learning_plan": result.get("learning_plan", []),
            "focus_areas": result.get("focus_areas", []),
            "estimated_time": result.get("estimated_time", "1-2 weeks"),
            "difficulty": result.get("difficulty", "intermediate"),
            "status": "plan_generated",
            "plan_method": "llm",
            "llm_provider": self.llm.provider
        }

    def _rule_based_plan(self, input_data: dict) -> dict:
        """Fallback rule-based plan"""
        level = input_data.get("performance_level", "Unknown")
        
        if level == "High Performer":
            plan = [
                "Work on advanced projects",
                "Explore real-world datasets",
                "Contribute to GitHub"
            ]
        elif level == "Moderate Performer":
            plan = [
                "Revise core concepts",
                "Practice more problems",
                "Build mini projects"
            ]
        else:
            plan = [
                "Focus on basics",
                "Follow structured tutorials",
                "Daily practice sessions"
            ]

        return {
            **input_data,
            "learning_plan": plan,
            "status": "plan_generated",
            "plan_method": "rule_based"
        }