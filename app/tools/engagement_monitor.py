import os
import json
from app.tools.base_tool import BaseTool
from app.core.llm_provider import get_llm_provider


class EngagementMonitorTool(BaseTool):
    def __init__(self):
        super().__init__("engagement_monitor_tool")
        self.llm = get_llm_provider()

    def run(self, input_data: dict) -> dict:
        student_id = input_data.get("student_id", "default_user")
        login_freq = input_data.get("login_frequency", 0)
        quiz_score = input_data.get("quiz_score", 0)
        
        # Use LLM for intelligent engagement analysis
        if self.llm.is_available():
            try:
                return self._llm_monitor(input_data)
            except Exception as e:
                print(f"LLM engagement monitoring failed: {e}, falling back to rule-based")
        
        # Fallback to rule-based
        return self._rule_based_monitor(input_data)

    def _llm_monitor(self, input_data: dict) -> dict:
        """Use LLM to analyze engagement patterns"""
        student_id = input_data.get("student_id", "default_user")
        login_freq = input_data.get("login_frequency", 0)
        quiz_score = input_data.get("quiz_score", 0)
        last_activity_days = input_data.get("last_activity_days", 0)
        submission_count = input_data.get("submission_count", 0)
        
        system_prompt = """You are an engagement specialist. Analyze student engagement patterns and identify:
1. Engagement status (active/at_risk/disengaged)
2. Warning signs
3. Intervention recommendations

Consider:
- Login frequency (logins per week)
- Quiz performance
- Days since last activity
- Submission patterns

Return ONLY valid JSON:
{
  "engagement_status": "<active|at_risk|disengaged>",
  "engagement_score": <0-100>,
  "warning_signs": ["<sign1>", "<sign2>"],
  "recommendations": ["<rec1>", "<rec2>"],
  "urgency": "<low|medium|high>"
}"""

        user_prompt = f"""Login Frequency: {login_freq} per week
Quiz Score: {quiz_score}/100
Last Activity: {last_activity_days} days ago
Submissions: {submission_count}

Analyze engagement patterns."""

        response = self.llm.generate(system_prompt, user_prompt)
        
        if not response:
            return self._rule_based_monitor(input_data)
        
        raw = response.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        
        return {
            **input_data,
            "engagement_status": result.get("engagement_status", "active"),
            "engagement_score": result.get("engagement_score", 50),
            "warning_signs": result.get("warning_signs", []),
            "recommendations": result.get("recommendations", []),
            "urgency": result.get("urgency", "low"),
            "monitoring_method": "llm",
            "llm_provider": self.llm.provider
        }

    def _rule_based_monitor(self, input_data: dict) -> dict:
        """Fallback rule-based monitoring"""
        login_freq = input_data.get("login_frequency", 0)
        quiz_score = input_data.get("quiz_score", 0)
        
        if login_freq < 2 or quiz_score < 50:
            status = "disengaged"
        else:
            status = "active"

        return {
            **input_data,
            "engagement_status": status,
            "monitoring_method": "rule_based"
        }