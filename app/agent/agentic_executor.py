"""
Agentic Executor - Makes intelligent decisions at each step
Uses LLM to reason about what to do next based on context and memory
"""
import json
import os
from typing import Dict, List, Optional, Any
from app.core.llm_provider import get_llm_provider
from app.core.logger import agent_logger


class AgenticExecutor:
    """
    Fully agentic executor that reasons about next actions.
    Instead of following a predefined plan, it decides what to do at each step.
    """
    
    def __init__(self, registry):
        self.registry = registry
        self.llm = get_llm_provider()
        
        if not self.llm.is_available():
            raise ValueError("LLM provider not available for agentic execution")
        
        self.max_steps = 10  # Prevent infinite loops
    
    def execute_agentic_flow(self, goal: str, initial_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute an agentic flow where the LLM decides what to do at each step.
        
        Args:
            goal: User's objective
            initial_data: Initial context data
            
        Returns:
            Final result with execution trace
        """
        context = {
            "goal": goal,
            "initial_data": initial_data,
            "current_data": initial_data.copy(),
            "execution_history": [],
            "step_count": 0
        }
        
        # First, check if we should retrieve memory
        student_id = initial_data.get("student_id")
        if student_id:
            memory_result = self._retrieve_memory(student_id)
            context["student_history"] = memory_result.get("history", [])
            context["history_count"] = memory_result.get("history_count", 0)
        else:
            context["student_history"] = []
            context["history_count"] = 0
        
        # Agentic loop: decide and execute until done
        while context["step_count"] < self.max_steps:
            context["step_count"] += 1
            
            # Ask LLM: What should I do next?
            decision = self._decide_next_action(context)
            agent_logger.info(f"STEP {context['step_count']}: LLM Decision: {decision.get('action')} - {decision.get('tool')}")
            
            if decision["action"] == "COMPLETE":
                # Agent decided we're done
                return self._format_final_result(context, decision)
            
            if decision["action"] == "USE_TOOL":
                # Execute the chosen tool
                tool_name = decision["tool"]
                tool_input = decision.get("tool_input", context["current_data"])
                
                agent_logger.log_tool_start(tool_name, tool_input)
                result = self._execute_tool(tool_name, tool_input)
                agent_logger.log_tool_end(tool_name, result if isinstance(result, dict) else {})
                
                # Record execution
                context["execution_history"].append({
                    "step": context["step_count"],
                    "action": "USE_TOOL",
                    "tool": tool_name,
                    "reasoning": decision.get("reasoning", ""),
                    "input_keys": sorted(tool_input.keys()),
                    "output_keys": sorted(result.keys()) if isinstance(result, dict) else []
                })
                
                # Update context with tool output
                if isinstance(result, dict):
                    context["current_data"].update(result)
                
                # Check for errors
                if "error" in result:
                    return self._format_error_result(context, result["error"])
            
            else:
                # Unknown action, stop
                break
        
        # Max steps reached
        return self._format_final_result(context, {
            "message": "Maximum steps reached",
            "status": "max_steps_reached"
        })
    
    def _retrieve_memory(self, student_id: str) -> Dict[str, Any]:
        """Retrieve student memory/history"""
        memory_tool = self.registry.get_tool("memory_manager_tool")
        if not memory_tool:
            return {"history": [], "history_count": 0}
        
        try:
            result = memory_tool.run({
                "student_id": student_id,
                "memory_action": "get"
            })
            return result
        except Exception:
            return {"history": [], "history_count": 0}
    
    def _decide_next_action(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use LLM to decide what to do next based on current context.
        
        Returns decision with:
        - action: "USE_TOOL" or "COMPLETE"
        - tool: tool name (if USE_TOOL)
        - reasoning: why this action
        - tool_input: optional custom input for tool
        """
        available_tools = self.registry.list_tools()
        tool_descriptions = self._get_tool_descriptions()
        
        system_prompt = """You are an intelligent educational AI agent. Your job is to decide what action to take next to achieve the user's goal.

AVAILABLE TOOLS:
{tool_descriptions}

DECISION PROCESS:
1. Analyze the goal and current context
2. Review student history to understand patterns
3. Decide if you need more information (use a tool) or if you can complete the task
4. Choose the most appropriate tool based on what's needed next

RULES:
- Consider student history when making decisions
- For submission evaluation: review → feedback → store memory → analyze → plan → communicate
- For learning help: retrieve content → communicate
- For engagement: monitor → analyze → communicate
- Always store important interactions in memory
- End with communication_tool to send message to student
- Return ONLY valid JSON, no markdown

OUTPUT FORMAT:
{{
  "action": "USE_TOOL" or "COMPLETE",
  "tool": "tool_name" (if USE_TOOL),
  "reasoning": "why this action",
  "message": "final message" (if COMPLETE)
}}"""

        user_prompt = {
            "goal": context["goal"],
            "current_data": self._sanitize_for_prompt(context["current_data"]),
            "student_history": context["student_history"][-3:] if context["student_history"] else [],
            "history_count": context["history_count"],
            "execution_history": context["execution_history"],
            "step_count": context["step_count"],
            "available_tools": available_tools
        }
        
        try:
            response = self.llm.generate(
                system_prompt.format(tool_descriptions=tool_descriptions),
                "CONTEXT:\n" + json.dumps(user_prompt, indent=2)
            )
            
            if not response:
                return {
                    "action": "COMPLETE",
                    "message": context["current_data"].get("message", "Task completed"),
                    "reasoning": "No LLM response"
                }
            
            raw = response.strip()
            raw = raw.replace("```json", "").replace("```", "").strip()
            
            decision = json.loads(raw)
            
            # Validate decision
            if decision.get("action") not in ["USE_TOOL", "COMPLETE"]:
                decision = {"action": "COMPLETE", "message": "Invalid action"}
            
            if decision.get("action") == "USE_TOOL" and not decision.get("tool"):
                decision = {"action": "COMPLETE", "message": "No tool specified"}
            
            return decision
            
        except Exception as e:
            agent_logger.error(f"Decision error: {e}")
            # Fallback: try to complete with current data
            return {
                "action": "COMPLETE",
                "message": context["current_data"].get("message", "Task completed"),
                "reasoning": f"Error in decision making: {e}"
            }
    
    def _execute_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool and return its output"""
        tool = self.registry.get_tool(tool_name)
        
        if not tool:
            return {"error": f"Tool {tool_name} not found"}
        
        try:
            return tool.run(input_data)
        except Exception as e:
            return {"error": f"Tool {tool_name} failed: {str(e)}"}
    
    def _get_tool_descriptions(self) -> str:
        """Get descriptions of all available tools"""
        descriptions = {
            "submission_reviewer_tool": "Reviews and scores student submissions (text/code)",
            "feedback_generator_tool": "Generates personalized feedback based on scores",
            "memory_manager_tool": "Stores/retrieves student history and progress",
            "analytics_tool": "Analyzes performance and classifies student level",
            "learning_planner_tool": "Creates personalized learning plans",
            "rag_retrieval_tool": "Retrieves educational content and explanations",
            "communication_tool": "Sends messages to students",
            "engagement_monitor_tool": "Monitors student engagement patterns"
        }
        
        available = self.registry.list_tools()
        return "\n".join([f"- {tool}: {descriptions.get(tool, 'No description')}" 
                         for tool in available])
    
    def _sanitize_for_prompt(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Remove large content from data for prompt efficiency"""
        sanitized = data.copy()
        
        # Truncate long content
        if "content" in sanitized and isinstance(sanitized["content"], str):
            if len(sanitized["content"]) > 500:
                sanitized["content"] = sanitized["content"][:500] + "... [truncated]"
        
        # Remove trace if present
        sanitized.pop("trace", None)
        
        return sanitized
    
    def _format_final_result(self, context: Dict[str, Any], decision: Dict[str, Any]) -> Dict[str, Any]:
        """Format the final result"""
        return {
            "student_id": context["current_data"].get("student_id", "unknown"),
            "message": decision.get("message") or context["current_data"].get("message", "Task completed"),
            "status": decision.get("status", "completed"),
            "score": context["current_data"].get("score"),
            "performance_level": context["current_data"].get("performance_level"),
            "learning_plan": context["current_data"].get("learning_plan"),
            "feedback": context["current_data"].get("feedback"),
            "trace": context["execution_history"],
            "steps_taken": context["step_count"]
        }
    
    def _format_error_result(self, context: Dict[str, Any], error: str) -> Dict[str, Any]:
        """Format error result"""
        return {
            "error": error,
            "trace": context["execution_history"],
            "steps_taken": context["step_count"]
        }
