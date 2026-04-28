"""
Memory Manager Tool - Stores and retrieves persistent student history.
"""
from typing import Dict, Any
from app.tools.base_tool import BaseTool
import json
import os

from app.core.config import memory_file_path
from app.core.logger import agent_logger

LEGACY_MEMORY_FILE = "app/memory/memory_store.json"

class MemoryManagerTool(BaseTool):
    """
    Manages persistent memory by storing and retrieving JSON-based student records.
    Allows the AI to recall past performance and interactions.
    """
    def __init__(self):
        super().__init__("memory_manager_tool")

        self._ensure_file()

    def _ensure_file(self):
        memory_file = memory_file_path()
        os.makedirs(os.path.dirname(memory_file), exist_ok=True)

        # One-time migration: if legacy exists and new doesn't, copy forward.
        if (not os.path.exists(memory_file)) and os.path.exists(LEGACY_MEMORY_FILE):
            try:
                with open(LEGACY_MEMORY_FILE, "r", encoding="utf-8") as src:
                    legacy = json.load(src) or {}
                with open(memory_file, "w", encoding="utf-8") as dst:
                    json.dump(legacy, dst, indent=4)
            except Exception:
                pass

        if not os.path.exists(memory_file):
            with open(memory_file, "w", encoding="utf-8") as f:
                json.dump({}, f)

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the memory manager tool.
        
        Args:
            input_data (dict): Contains 'memory_action' ('get' or 'store') and data to store.
            
        Returns:
            dict: The stored memory confirmation or retrieved history.
        """
        # Input Validation Guardrail
        if not isinstance(input_data, dict):
            agent_logger.warning("MemoryManagerTool received non-dict input. Falling back to default.")
            input_data = {}
            
        self._ensure_file()
        memory_file = memory_file_path()
        with open(memory_file, "r", encoding="utf-8") as f:
            data = json.load(f) or {}

        student_id = input_data.get("student_id", "default_user")
        action = input_data.get("memory_action", "store")  # store | get

        if action == "get":
            history = data.get(student_id, [])
            return {
                "student_id": student_id,
                "memory_action": "get",
                "history": history,
                "history_count": len(history)
            }

        if student_id not in data:
            data[student_id] = []

        record = {
            "score": input_data.get("score"),
            "feedback": input_data.get("feedback"),
            "suggestion": input_data.get("suggestion"),
            "performance_level": input_data.get("performance_level"),
            "engagement_status": input_data.get("engagement_status"),
            "timestamp": input_data.get("timestamp"),
            "goal": input_data.get("goal"),
        }
        # Keep the record compact; remove Nones.
        record = {k: v for k, v in record.items() if v is not None}
        data[student_id].append(record)

        with open(memory_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

        return {
            "message": "Memory stored",
            "student_id": student_id,
            "history_count": len(data[student_id]),
            "memory_action": "store",
            "score": input_data.get("score"),
            "feedback": input_data.get("feedback"),
            "suggestion": input_data.get("suggestion"),
            "performance_level": input_data.get("performance_level")
        }