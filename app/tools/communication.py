"""
Communication Tool - Generates personalized messages for students.
"""
import os
import json
from typing import Dict, Any
from app.tools.base_tool import BaseTool
from app.core.llm_provider import get_llm_provider
from app.core.logger import agent_logger


class CommunicationTool(BaseTool):
    """
    Generates personalized, pedagogical messages to the student 
    based on their current context, performance, and history.
    """
    def __init__(self):
        super().__init__("communication_tool")
        self.llm = get_llm_provider()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the communication tool.
        
        Args:
            input_data (dict): Contains context like performance_level and score.
            
        Returns:
            dict: The generated message and tone.
        """
        # Input Validation Guardrail
        if not isinstance(input_data, dict):
            agent_logger.warning("CommunicationTool received non-dict input. Falling back to default.")
            input_data = {}
            
        student_id = input_data.get("student_id", "default_user")
        level = input_data.get("performance_level", "Unknown")
        engagement_status = input_data.get("engagement_status")
        intent = input_data.get("intent")

        # Use LLM for personalized messages
        if self.llm.is_available():
            try:
                return self._llm_generate_message(input_data)
            except Exception as e:
                agent_logger.error(f"LLM message generation failed: {e}, falling back to rule-based")
        
        # Fallback to rule-based
        return self._rule_based_message(input_data)

    def _llm_generate_message(self, input_data: dict) -> dict:
        """Use LLM to generate personalized message"""
        student_id = input_data.get("student_id", "default_user")
        level = input_data.get("performance_level", "Unknown")
        score = input_data.get("score", 0)
        feedback = input_data.get("feedback", "")
        learning_plan = input_data.get("learning_plan", [])
        engagement_status = input_data.get("engagement_status")
        
        system_prompt = """You are a supportive educational mentor. Create a personalized message for the student based on their performance and context.

The message should:
1. Be encouraging and supportive
2. Acknowledge their current level
3. Provide clear next steps
4. Be concise (2-3 sentences)
5. Match their emotional state

Return ONLY valid JSON:
{
  "message": "<personalized message>",
  "tone": "<encouraging|supportive|motivational|celebratory>"
}"""

        context = f"""Performance Level: {level}
Score: {score}/100
Feedback: {feedback}
Learning Plan: {learning_plan}
Engagement: {engagement_status or 'active'}

Generate a personalized message."""

        response = self.llm.generate(system_prompt, context)
        
        if not response:
            return self._rule_based_message(input_data)
        
        raw = response.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        
        return {
            **input_data,
            "message": result.get("message", "Keep up the great work!"),
            "tone": result.get("tone", "encouraging"),
            "status": "sent",
            "message_method": "llm",
            "llm_provider": self.llm.provider
        }

    def _rule_based_message(self, input_data: dict) -> dict:
        """Fallback rule-based message"""
        level = input_data.get("performance_level", "Unknown")
        engagement_status = input_data.get("engagement_status")
        intent = input_data.get("intent")

        if intent == "learning_help":
            message = "Here's a focused explanation and next steps based on what you asked."
        elif engagement_status == "disengaged":
            message = "We noticed lower activity recently. Want a quick 7-day comeback plan and reminders?"
        elif level == "At Risk":
            message = "We noticed you're struggling. Let's get back on track with a short plan and daily check-ins."
        elif level == "Moderate Performer":
            message = "You're doing well - let's improve consistency and depth with a focused practice plan."
        else:
            message = "Great work! Keep pushing forward with slightly harder challenges."

        return {
            **input_data,
            "message": message,
            "status": "sent",
            "message_method": "rule_based"
        }