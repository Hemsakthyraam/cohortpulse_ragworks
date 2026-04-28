"""
RAG Retrieval Tool - Fetches educational content from the FAISS vector database.
"""
import os
import json
from typing import Dict, Any
from app.tools.base_tool import BaseTool
from app.core.llm_provider import get_llm_provider
from app.rag.retriever import retrieve
from app.core.logger import agent_logger


class RagRetrievalTool(BaseTool):
    """
    Retrieves semantic context from the FAISS Vector RAG database 
    and uses the NVIDIA LLM to explain concepts clearly to the student.
    """
    def __init__(self):
        super().__init__("rag_retrieval_tool")
        self.llm = get_llm_provider()

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the RAG retrieval tool.
        
        Args:
            input_data (dict): Must contain 'query' or 'content'.
            
        Returns:
            dict: The generated explanation and related concepts.
        """
        # Input Validation Guardrail
        if not isinstance(input_data, dict):
            agent_logger.warning("RagRetrievalTool received non-dict input. Falling back to default.")
            input_data = {}
            
        student_id = input_data.get("student_id", "default_user")
        query = input_data.get("query") or input_data.get("content", "")
        
        # Use LLM for intelligent content retrieval and explanation
        if self.llm.is_available() and query:
            try:
                return self._llm_retrieve(input_data)
            except Exception as e:
                agent_logger.error(f"LLM retrieval failed: {e}, falling back to simple FAISS retrieval")
        
        # Fallback to simple retrieval
        return self._simple_retrieve(input_data)

    def _llm_retrieve(self, input_data: dict) -> dict:
        """Use LLM to provide educational content"""
        student_id = input_data.get("student_id", "default_user")
        query = input_data.get("query") or input_data.get("content", "")
        performance_level = input_data.get("performance_level", "Unknown")
        history = input_data.get("history", [])
        
        system_prompt = """You are an expert educational content provider. Based on the student's query and context:
1. Provide a clear, accurate explanation
2. Include relevant examples
3. Suggest related concepts to explore
4. Adapt complexity to their level

Be clear, accurate, and pedagogical.

Return ONLY valid JSON:
{
  "explanation": "<detailed explanation>",
  "examples": ["<example1>", "<example2>"],
  "key_concepts": ["<concept1>", "<concept2>"],
  "related_topics": ["<topic1>", "<topic2>"],
  "difficulty_level": "<beginner|intermediate|advanced>"
}"""

        # Analyze past struggles from history
        past_topics = []
        if history:
            for h in history[-3:]:
                if h.get("feedback"):
                    past_topics.append(h.get("feedback", "")[:100])
                    
        # RETRIEVE ACTUAL CONTEXT FROM FAISS RAG DB
        context_data = retrieve(query, top_k=1)
        
        context = f"""Query: {query}
Student Level: {performance_level}
Past Struggles: {', '.join(past_topics) if past_topics else 'None'}
Knowledge Base Context: {context_data}

Provide educational content heavily utilizing the Knowledge Base Context provided above. If the Knowledge Base Context says 'No relevant content found', rely on your general knowledge but mention that it is outside the core curriculum."""

        response = self.llm.generate(system_prompt, context)
        
        if not response:
            return self._simple_retrieve(input_data)
        
        raw = response.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        
        return {
            **input_data,
            "query": query,
            "retrieved_content": result.get("explanation", ""),
            "examples": result.get("examples", []),
            "key_concepts": result.get("key_concepts", []),
            "related_topics": result.get("related_topics", []),
            "difficulty_level": result.get("difficulty_level", "intermediate"),
            "retrieval_method": "llm",
            "llm_provider": self.llm.provider
        }

    def _simple_retrieve(self, input_data: dict) -> dict:
        """Fallback simple retrieval using FAISS without LLM generation"""
        query = input_data.get("query") or input_data.get("content", "")
        
        # Use our new FAISS retriever directly!
        result = retrieve(query)
        
        return {
            **input_data,
            "query": query,
            "retrieved_content": result,
            "retrieval_method": "faiss_direct"
        }