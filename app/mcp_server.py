"""
MCP Server - Exposes all tools via Model Context Protocol (FastMCP)

This server runs as a subprocess and exposes tools via stdio transport.
The main FastAPI app connects to this server via MCP client.
"""

from fastmcp import FastMCP

# Import all tool implementations
from app.tools.submission_reviewer import SubmissionReviewerTool
from app.tools.feedback_generator import FeedbackGeneratorTool
from app.tools.memory_manager import MemoryManagerTool
from app.tools.analytics import AnalyticsTool
from app.tools.learning_planner import LearningPlannerTool
from app.rag.rag_retrieval import RagRetrievalTool
from app.tools.communication import CommunicationTool
from app.tools.engagement_monitor import EngagementMonitorTool

# Initialize FastMCP server
mcp = FastMCP("CohortPulse MCP Server")

# Initialize tool instances
submission_reviewer = SubmissionReviewerTool()
feedback_generator = FeedbackGeneratorTool()
memory_manager = MemoryManagerTool()
analytics = AnalyticsTool()
learning_planner = LearningPlannerTool()
rag_retrieval = RagRetrievalTool()
communication = CommunicationTool()
engagement_monitor = EngagementMonitorTool()


# Tool 1: Submission Reviewer
@mcp.tool()
def submission_reviewer_tool(
    student_id: str,
    content: str,
    submission_type: str = "code"
) -> dict:
    """
    Evaluates student submissions (code or text) and provides scores and feedback.
    
    Args:
        student_id: Unique identifier for the student
        content: The submission content (code or text)
        submission_type: Type of submission ('code' or 'text')
    
    Returns:
        Dictionary with score, feedback, strengths, and improvements
    """
    return submission_reviewer.run({
        "student_id": student_id,
        "content": content,
        "submission_type": submission_type
    })


# Tool 2: Feedback Generator
@mcp.tool()
def feedback_generator_tool(
    student_id: str,
    score: int,
    feedback: str,
    content: str = ""
) -> dict:
    """
    Generates personalized feedback and improvement suggestions based on scores.
    
    Args:
        student_id: Unique identifier for the student
        score: Submission score (0-100)
        feedback: Initial feedback from reviewer
        content: Original submission content
    
    Returns:
        Dictionary with suggestions, next steps, and encouragement
    """
    return feedback_generator.run({
        "student_id": student_id,
        "score": score,
        "feedback": feedback,
        "content": content
    })


# Tool 3: Memory Manager
@mcp.tool()
def memory_manager_tool(
    memory_action: str,
    student_id: str,
    score: int = 0,
    feedback: str = "",
    goal: str = ""
) -> dict:
    """
    Stores and retrieves persistent student history and interactions.
    
    Args:
        memory_action: Action to perform ('store' or 'get')
        student_id: Unique identifier for the student
        score: Score to store (for 'store' action)
        feedback: Feedback to store (for 'store' action)
        goal: Goal/context to store (for 'store' action)
    
    Returns:
        Dictionary with stored data or retrieved history
    """
    return memory_manager.run({
        "memory_action": memory_action,
        "student_id": student_id,
        "score": score,
        "feedback": feedback,
        "goal": goal
    })


# Tool 4: Analytics
@mcp.tool()
def analytics_tool(
    student_id: str,
    score: int,
    feedback: str = "",
    history: list = None,
    engagement_status: str = ""
) -> dict:
    """
    Analyzes student performance and classifies performance level.
    
    Args:
        student_id: Unique identifier for the student
        score: Current score (0-100)
        feedback: Current feedback
        history: Historical performance data
        engagement_status: Current engagement status
    
    Returns:
        Dictionary with performance level, trend, and risk factors
    """
    return analytics.run({
        "student_id": student_id,
        "score": score,
        "feedback": feedback,
        "history": history or [],
        "engagement_status": engagement_status
    })


# Tool 5: Learning Planner
@mcp.tool()
def learning_planner_tool(
    student_id: str,
    performance_level: str,
    score: int = 0,
    feedback: str = ""
) -> dict:
    """
    Creates personalized learning plans based on performance level.
    
    Args:
        student_id: Unique identifier for the student
        performance_level: Performance classification
        score: Current score
        feedback: Current feedback
    
    Returns:
        Dictionary with learning plan, focus areas, and estimated time
    """
    return learning_planner.run({
        "student_id": student_id,
        "performance_level": performance_level,
        "score": score,
        "feedback": feedback
    })


# Tool 6: RAG Retrieval
@mcp.tool()
def rag_retrieval_tool(
    student_id: str,
    query: str
) -> dict:
    """
    Retrieves relevant educational content from knowledge base using RAG.
    
    Args:
        student_id: Unique identifier for the student
        query: Question or topic to search for
    
    Returns:
        Dictionary with retrieved content and sources
    """
    return rag_retrieval.run({
        "student_id": student_id,
        "query": query
    })


# Tool 7: Communication
@mcp.tool()
def communication_tool(
    student_id: str,
    score: int = 0,
    performance_level: str = "",
    feedback: str = "",
    learning_plan: list = None
) -> dict:
    """
    Generates personalized messages for students based on their performance.
    
    Args:
        student_id: Unique identifier for the student
        score: Current score
        performance_level: Performance classification
        feedback: Current feedback
        learning_plan: Personalized learning plan
    
    Returns:
        Dictionary with message and tone
    """
    return communication.run({
        "student_id": student_id,
        "score": score,
        "performance_level": performance_level,
        "feedback": feedback,
        "learning_plan": learning_plan or []
    })


# Tool 8: Engagement Monitor
@mcp.tool()
def engagement_monitor_tool(
    student_id: str,
    login_frequency: int = 0,
    quiz_score: int = 0
) -> dict:
    """
    Monitors student engagement and detects dropout risk.
    
    Args:
        student_id: Unique identifier for the student
        login_frequency: Number of logins in recent period
        quiz_score: Recent quiz score
    
    Returns:
        Dictionary with engagement status and risk level
    """
    return engagement_monitor.run({
        "student_id": student_id,
        "login_frequency": login_frequency,
        "quiz_score": quiz_score
    })


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
