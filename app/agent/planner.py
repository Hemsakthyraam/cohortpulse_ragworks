import ast
import json
import os
from typing import List, Optional
from app.core.llm_provider import get_llm_provider
from app.core.logger import agent_logger


class AgentPlanner:
    """
    Fully LLM-based planner supporting multiple LLM providers.
    Analyzes user goals and selects appropriate tool sequences dynamically.
    """

    def __init__(self):
        self.llm = get_llm_provider()
        if not self.llm.is_available():
            raise ValueError(
                "LLM provider not available. "
                "LLM-based planner requires a valid API key."
            )

    def plan(self, user_goal: str, available_tools: List[str]) -> List[str]:
        """
        Generate a tool execution plan using the active LLM (NVIDIA).
        
        Args:
            user_goal: The user's objective
            available_tools: List of available tool names
            
        Returns:
            Ordered list of tool names to execute
        """
        if not available_tools:
            return []

        system_prompt = """You are an intelligent Agent Planner for an educational AI system.

Your task is to analyze the user's goal and create an optimal sequence of tools to achieve it.

AVAILABLE TOOLS AND THEIR PURPOSES:
- submission_reviewer_tool: Reviews and scores student submissions (assignments, code, text)
- feedback_generator_tool: Generates personalized feedback based on review results
- memory_manager_tool: Stores and retrieves student history and progress
- analytics_tool: Analyzes performance metrics and classifies student performance level
- learning_planner_tool: Creates personalized learning plans based on performance
- rag_retrieval_tool: Retrieves relevant educational content and explanations
- communication_tool: Sends messages and notifications to students
- engagement_monitor_tool: Monitors student engagement and activity patterns

COMMON WORKFLOWS:

1. SUBMISSION EVALUATION:
   submission_reviewer_tool → feedback_generator_tool → memory_manager_tool → 
   analytics_tool → learning_planner_tool → communication_tool

2. ENGAGEMENT MONITORING:
   engagement_monitor_tool → analytics_tool → communication_tool

3. LEARNING ASSISTANCE:
   rag_retrieval_tool → communication_tool

4. PERFORMANCE ANALYSIS:
   memory_manager_tool → analytics_tool → learning_planner_tool → communication_tool

RULES:
1. Return ONLY a JSON array of tool names (no markdown, no explanation)
2. Use ONLY tools from the AvailableTools list provided
3. Order matters - tools execute sequentially, each receiving the previous tool's output
4. Choose the minimal necessary sequence to achieve the goal
5. Always end with communication_tool if the user expects a response
6. For submission-related goals, include the full evaluation pipeline
7. Consider data dependencies - ensure earlier tools provide data needed by later ones

OUTPUT FORMAT: ["tool1", "tool2", "tool3"]"""

        user_prompt = {
            "Goal": user_goal,
            "AvailableTools": available_tools,
        }

        try:
            response = self.llm.generate(
                system_prompt,
                "USER REQUEST:\n" + json.dumps(user_prompt, indent=2)
            )
            
            if not response:
                agent_logger.warning("LLM returned no response, triggering rule-based fallback.")
                plan = self._fallback_plan(user_goal, available_tools)
                agent_logger.log_plan(plan)
                return plan
            
            raw = response.strip()
            # Clean markdown formatting if present
            raw = raw.replace("```json", "").replace("```", "").strip()

            # Try JSON parsing first
            plan = None
            try:
                plan = json.loads(raw)
            except json.JSONDecodeError:
                # Fallback to ast.literal_eval for Python-like lists (safe evaluation)
                try:
                    plan = ast.literal_eval(raw)
                except (ValueError, SyntaxError):
                    agent_logger.warning(f"Failed to parse LLM response securely: {raw}")
                    plan = []

            # Validate and filter plan
            if not isinstance(plan, list):
                agent_logger.warning(f"LLM returned non-list: {plan}")
                plan = []

            # Ensure all tools exist in available_tools (Tool Validation Guardrail)
            available_set = set(available_tools)
            validated_plan = [t for t in plan if isinstance(t, str) and t in available_set]

            if not validated_plan:
                agent_logger.warning(f"No valid tools in parsed plan. Original: {plan}. Triggering fallback.")
                validated_plan = self._fallback_plan(user_goal, available_tools)

            agent_logger.log_plan(validated_plan)
            return validated_plan

        except Exception as e:
            agent_logger.error(f"LLM Planner Error: {e}. Triggering rule-based fallback.")
            plan = self._fallback_plan(user_goal, available_tools)
            agent_logger.log_plan(plan)
            return plan
    
    def _fallback_plan(self, user_goal: str, available_tools: List[str]) -> List[str]:
        """Intelligent fallback based on goal keywords"""
        if not available_tools:
            return []
        
        available_set = set(available_tools)
        goal_lower = user_goal.lower()
        
        if any(kw in goal_lower for kw in ["submission", "evaluate", "review", "grade"]):
            plan = ["submission_reviewer_tool", "feedback_generator_tool", "memory_manager_tool", 
                   "analytics_tool", "learning_planner_tool", "communication_tool"]
        elif any(kw in goal_lower for kw in ["engagement", "activity", "inactive"]):
            plan = ["engagement_monitor_tool", "analytics_tool", "communication_tool"]
        elif any(kw in goal_lower for kw in ["learn", "help", "explain", "understand"]):
            plan = ["rag_retrieval_tool", "communication_tool"]
        else:
            plan = ["communication_tool"]
        
        # Filter by available tools
        validated_plan = [t for t in plan if t in available_set]
        
        # Last resort: use first available tool
        if not validated_plan and available_tools:
            validated_plan = [available_tools[0]]
        
        return validated_plan