"""
Analytics Tool - Classifies student performance levels based on scores and history.
"""
import os
import json
from typing import Dict, Any
from app.tools.base_tool import BaseTool
from app.core.llm_provider import get_llm_provider
from app.core.logger import agent_logger


class AnalyticsTool(BaseTool):
    """
    Analyzes student performance data (score, history, engagement) 
    and classifies them into performance tiers (High, Moderate, At Risk).
    Uses NVIDIA LLM for deep analysis with a rule-based fallback.
    """
    def __init__(self):
        super().__init__("analytics_tool")
        self.llm = get_llm_provider()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the analytics tool.
        
        Args:
            input_data (dict): Must contain 'student_id' and 'score'.
            
        Returns:
            dict: The analysis results including 'performance_level'.
        """
        # Input Validation Guardrail
        if not isinstance(input_data, dict):
            agent_logger.warning("AnalyticsTool received non-dict input. Falling back to default.")
            input_data = {}
            
        student_id = input_data.get("student_id", "default_user")
        
        # Ensure score is an integer
        try:
            score = int(input_data.get("score", 0))
            input_data["score"] = score
        except (ValueError, TypeError):
            agent_logger.warning(f"Invalid score format in AnalyticsTool: {input_data.get('score')}. Defaulting to 0.")
            input_data["score"] = 0
        
        # Use LLM for intelligent performance analysis
        if self.llm.is_available():
            try:
                return self._llm_analyze(input_data)
            except Exception as e:
                agent_logger.error(f"LLM analysis failed: {e}, falling back to rule-based")
        
        # Fallback to rule-based
        return self._rule_based_analyze(input_data)

    def _llm_analyze(self, input_data: dict) -> dict:
        """Use LLM to analyze performance with context"""
        student_id = input_data.get("student_id", "default_user")
        score = input_data.get("score", 0)
        feedback = input_data.get("feedback", "")
        history = input_data.get("history", [])
        engagement_status = input_data.get("engagement_status")
        
        system_prompt = """You are an educational data analyst. Analyze the student's performance considering:
1. Current score
2. Historical performance (if available)
3. Engagement patterns
4. Feedback quality

Classify them into one of these levels:
- "High Performer" (80-100): Consistently strong, ready for advanced work
- "Moderate Performer" (60-79): Solid foundation, needs refinement
- "At Risk" (0-59): Struggling, needs intervention

Also provide:
- Performance trend (improving/stable/declining)
- Risk factors (if any)
- Strengths

Return ONLY valid JSON:
{
  "performance_level": "<High Performer|Moderate Performer|At Risk>",
  "trend": "<improving|stable|declining>",
  "risk_factors": ["<factor1>", "<factor2>"],
  "strengths": ["<strength1>", "<strength2>"],
  "confidence": <0-100>
}"""

        # Build context
        history_summary = ""
        if history and len(history) > 0:
            recent_scores = [h.get("score", 0) for h in history[-3:]]
            history_summary = f"Recent scores: {recent_scores}"
        
        user_prompt = f"""Current Score: {score}/100
Feedback: {feedback}
{history_summary}
Engagement: {engagement_status or 'active'}

Analyze this student's performance."""

        response = self.llm.generate(system_prompt, user_prompt)
        
        if not response:
            return self._rule_based_analyze(input_data)
        
        raw = response.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        
        return {
            **input_data,
            "performance_level": result.get("performance_level", "Moderate Performer"),
            "trend": result.get("trend", "stable"),
            "risk_factors": result.get("risk_factors", []),
            "strengths": result.get("strengths", []),
            "confidence": result.get("confidence", 80),
            "analysis_method": "llm",
            "llm_provider": self.llm.provider
        }

    def _rule_based_analyze(self, input_data: dict) -> dict:
        """Fallback rule-based analysis"""
        score = input_data.get("score", 0)
        
        if score >= 80:
            level = "High Performer"
        elif score >= 60:
            level = "Moderate Performer"
        else:
            level = "At Risk"

        return {
            **input_data,
            "performance_level": level,
            "analysis_method": "rule_based"
        }