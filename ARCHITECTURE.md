# CohortPulse AI - Complete Architecture

## System Overview

CohortPulse AI is a fully agentic educational system with three layers of intelligence:

1. **Agentic Decision Making** - LLM decides what to do at each step
2. **MCP Integration** - Proper Model Context Protocol for tool execution
3. **LLM-Powered Tools** - Intelligent, context-aware tool responses

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Server (main.py)                      │
│                                                                  │
│  POST /run-agent → AgenticExecutor                              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              Agentic Executor (LLM Decision Loop)                │
│                                                                  │
│  1. Retrieve Memory (automatic)                                 │
│  2. LLM Decision: What should I do next?                        │
│  3. Execute chosen tool via registry                            │
│  4. Update context with results                                 │
│  5. Repeat until LLM decides "COMPLETE"                         │
│                                                                  │
│  Max Steps: 10 (prevents infinite loops)                        │
│  Model: Gemini 2.5 Flash                                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Tool Registry                                 │
│                                                                  │
│  Manages 8 tools via MCPToolAdapter                             │
│  - register(tool)                                               │
│  - get_tool(name)                                               │
│  - list_tools()                                                 │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              MCP Tool Adapter (BaseTool Bridge)                  │
│                                                                  │
│  Adapts MCP tools to BaseTool interface                         │
│  run(input_data) → call_mcp_tool_sync(name, data)              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              MCP Client (Background Runner)                      │
│                                                                  │
│  - Persistent stdio connection to MCP server                    │
│  - Dedicated event loop thread                                  │
│  - Argument filtering by tool schema                            │
│  - Sync wrapper for agent pipeline                              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MCP Server (FastMCP)                          │
│                                                                  │
│  Exposes 8 tools via stdio transport                            │
│  Each tool wraps actual implementation                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              Tool Implementations (7 LLM-Powered)                │
│                                                                  │
│  ✅ submission_reviewer_tool    ← NVIDIA NIM (Llama 3.1 70B)    │
│  ✅ feedback_generator_tool     ← NVIDIA NIM (Llama 3.1 70B)    │
│  ✅ learning_planner_tool       ← NVIDIA NIM (Llama 3.1 70B)    │
│  ✅ communication_tool          ← NVIDIA NIM (Llama 3.1 70B)    │
│  ✅ analytics_tool              ← NVIDIA NIM (Llama 3.1 70B)    │
│  ✅ engagement_monitor_tool     ← NVIDIA NIM (Llama 3.1 70B)    │
│  ✅ rag_retrieval_tool          ← NVIDIA NIM (Llama 3.1 70B)    │
│  ⚙️  memory_manager_tool        (storage, no LLM needed)        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow

### Complete Request Flow

```
1. HTTP Request
   POST /run-agent
   {goal, data: {student_id, content, ...}}
   ↓

2. AgenticExecutor.execute_agentic_flow()
   ↓

3. Memory Retrieval (automatic)
   memory_manager_tool.run({"memory_action": "get"})
   → Returns student history
   ↓

4. Agent Decision Loop (repeats until complete)
   ┌─────────────────────────────────────┐
   │ LLM Decision:                       │
   │ "Given goal, history, and context,  │
   │  what should I do next?"            │
   │                                     │
   │ Returns:                            │
   │ - action: "USE_TOOL" or "COMPLETE" │
   │ - tool: tool name                   │
   │ - reasoning: why this action        │
   └─────────────────────────────────────┘
   ↓
   If USE_TOOL:
   ├─ Registry.get_tool(tool_name)
   ├─ MCPToolAdapter.run(input_data)
   ├─ call_mcp_tool_sync(tool_name, data)
   ├─ MCP Client → MCP Server → Tool Implementation
   ├─ Result returned through chain
   ├─ Context updated with result
   └─ Loop continues
   ↓
   If COMPLETE:
   └─ Exit loop
   ↓

5. Format Final Result
   {
     student_id, score, message,
     performance_level, learning_plan,
     steps_taken, trace: [...]
   }
   ↓

6. HTTP Response
   {mode: "agentic", result: {...}}
```

---

## Component Details

### 1. Agentic Executor
**File**: `app/agent/agentic_executor.py`

**Purpose**: Intelligent agent that decides what to do at each step

**Key Methods**:
- `execute_agentic_flow(goal, data)` - Main entry point
- `_decide_next_action(context)` - LLM decision making
- `_execute_tool(tool_name, input_data)` - Tool execution
- `_retrieve_memory(student_id)` - Memory retrieval

**Configuration**:
- `max_steps = 10` - Prevents infinite loops
- `model_name = "meta/llama-3.1-70b-instruct"` - NVIDIA NIM LLM model

### 2. MCP Server
**File**: `app/mcp_server.py`

**Purpose**: Exposes tools via Model Context Protocol

**Features**:
- FastMCP framework
- Stdio transport (subprocess)
- 8 tool endpoints
- Schema validation

**Tools Exposed**:
1. submission_reviewer_tool
2. feedback_generator_tool
3. memory_manager_tool
4. analytics_tool
5. learning_planner_tool
6. rag_retrieval_tool
7. communication_tool
8. engagement_monitor_tool

### 3. MCP Client
**File**: `app/agent/mcp_client.py`

**Purpose**: Connects to MCP server via stdio

**Features**:
- Background runner (persistent connection)
- Dedicated event loop thread
- Argument filtering by schema
- Sync wrapper for agent

**Key Classes**:
- `MCPStdioClient` - Stdio client
- `_MCPBackgroundRunner` - Background thread
- `call_mcp_tool_sync()` - Sync wrapper

### 4. Tool Registry
**File**: `app/registry/tool_registry.py`

**Purpose**: Manages tool registration and lookup

**Methods**:
- `register(tool)` - Register a tool
- `get_tool(name)` - Get tool by name
- `list_tools()` - List all tools

### 5. LLM-Powered Tools

#### Submission Reviewer Tool
**File**: `app/tools/submission_reviewer.py`

**LLM Usage**: Evaluates submission quality
- Analyzes content depth and clarity
- Provides detailed feedback
- Identifies strengths and improvements
- Returns: score, feedback, strengths, improvements

**Fallback**: Rule-based scoring by word/line count

#### Feedback Generator Tool
**File**: `app/tools/feedback_generator.py`

**LLM Usage**: Creates personalized suggestions
- Generates specific, actionable advice
- Creates next steps
- Provides encouragement
- Returns: suggestion, next_steps, encouragement

**Fallback**: Generic suggestions by score range

#### Learning Planner Tool
**File**: `app/tools/learning_planner.py`

**LLM Usage**: Creates customized learning plans
- Matches student skill level
- Includes 3-5 concrete steps
- Estimates time and difficulty
- Returns: learning_plan, focus_areas, estimated_time

**Fallback**: Template plans by performance level

#### Communication Tool
**File**: `app/tools/communication.py`

**LLM Usage**: Generates personalized messages
- Acknowledges current performance
- Provides clear next steps
- Matches emotional state
- Returns: message, tone

**Fallback**: Template messages by level

#### Analytics Tool
**File**: `app/tools/analytics.py`

**LLM Usage**: Smart performance classification
- Considers score and context
- Returns: performance_level

**Fallback**: Simple threshold-based classification

#### Engagement Monitor Tool
**File**: `app/tools/engagement_monitor.py`

**LLM Usage**: Pattern detection in engagement
- Analyzes activity patterns
- Returns: engagement_status

**Fallback**: Simple metric-based detection

#### RAG Retrieval Tool
**File**: `app/tools/rag_retrieval.py`

**LLM Usage**: Enhanced content retrieval
- Retrieves and summarizes content
- Returns: retrieved_content

**Fallback**: Direct knowledge base lookup

### 6. Memory Manager Tool
**File**: `app/tools/memory_manager.py`

**Purpose**: Stores and retrieves student history

**No LLM**: Pure storage/retrieval operation

**Actions**:
- `"store"` - Save student data
- `"get"` - Retrieve student history

**Storage**: `data/memory_store.json`

---

## LLM Integration

### Model Configuration

**Model**: meta/llama-3.1-70b-instruct  
**Provider**: NVIDIA NIM (NVIDIA Inference Microservices)  
**Configuration**: `NVIDIA_API_KEY_1` and `NVIDIA_API_KEY_2` in `.env`

### Initialization Pattern

```python
import os
from openai import OpenAI

class LLMProvider:
    def __init__(self):
        self.api_keys = [
            os.getenv("NVIDIA_API_KEY_1"),
            os.getenv("NVIDIA_API_KEY_2")
        ]
        self.current_key_index = 0
        self.client = self._create_client()
    
    def _create_client(self):
        return OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=self.api_keys[self.current_key_index]
        )
```

### LLM Call Pattern

```python
def run(self, input_data: dict) -> dict:
    if self._model:
        try:
            return self._llm_method(input_data)
        except Exception as e:
            print(f"LLM failed: {e}, using fallback")
    
    return self._rule_based_method(input_data)
```

### LLM Calls Per Request

**Typical Flow** (~11 calls):
1. Agent decision - LLM
2. Submission review - LLM
3. Agent decision - LLM
4. Feedback generation - LLM
5. Agent decision - LLM
6. Memory storage - No LLM
7. Agent decision - LLM
8. Analytics - LLM
9. Agent decision - LLM
10. Learning plan - LLM
11. Agent decision - LLM
12. Communication - LLM
13. Agent decision - LLM (COMPLETE)

---

## Memory System

### Storage Format

```json
{
  "student_id": [
    {
      "score": 72,
      "feedback": "Decent submission...",
      "performance_level": "Moderate Performer",
      "timestamp": "2026-04-25T12:00:00Z",
      "goal": "Evaluate submission"
    }
  ]
}
```

### Automatic Retrieval

Before agent loop starts:
```python
if student_id:
    memory = retrieve_memory(student_id)
    context["student_history"] = memory["history"]
    context["history_count"] = memory["history_count"]
```

### Pattern Recognition

Agent considers:
- Past scores and trends
- Previous feedback
- Performance patterns
- Engagement history

---

## Error Handling

### LLM Failures
- Every LLM tool has rule-based fallback
- Graceful degradation
- System continues working

### Tool Failures
- Error returned in result
- Execution trace preserved
- Agent can adapt

### Rate Limits
- NVIDIA NIM free tier: Multiple API keys for rotation
- Automatic key rotation on rate limit
- Consider paid tier for production

### Max Steps Protection
- Agent stops after 10 steps
- Prevents infinite loops
- Returns current state

---

## Performance Characteristics

### Response Time
- Agent decisions: ~2-3s each
- LLM tool calls: ~2-4s each
- Total: ~20-40s per request

### API Usage
- ~11 LLM calls per request
- ~5,000-10,000 tokens total
- Free tier sufficient for testing

### Optimization Strategies
1. **Caching** - Cache common patterns
2. **Batching** - Combine LLM calls
3. **Selective LLM** - Use rules for simple cases
4. **Streaming** - Stream responses

---

## Security Considerations

### API Keys
- Store in `.env` file
- Never commit to git
- Use environment variables

### Input Validation
- Validate all user inputs
- Sanitize content
- Limit content length

### Rate Limiting
- Respect API limits
- Implement request throttling
- Monitor usage

---

## Deployment

### Requirements
- Python 3.8+
- NVIDIA API key (free tier available at build.nvidia.com)
- 512MB RAM minimum
- 1GB disk space

### Environment Variables
```bash
LLM_PROVIDER=nvidia
NVIDIA_API_KEY_1=nvapi-your_key_here
NVIDIA_API_KEY_2=nvapi-your_fallback_key_here
```

### Production Considerations
- Use paid API tier
- Implement caching
- Add monitoring
- Set up logging
- Configure rate limits

---

## Testing

### System Verification
```bash
python tests/verify_system.py
```
Checks: structure, files, imports, MCP, registry

### LLM Verification
```bash
python tests/verify_llm_tools.py
```
Checks: LLM integration, fallbacks, models

### Functional Tests
```bash
python tests/test_agentic_simple.py
python tests/test_agentic_flow.py
python tests/test_key_scenarios.py
```

---

## Monitoring

### Logging
- Agent decisions logged
- Tool executions logged
- Errors logged with context
- Performance metrics tracked

### Metrics to Track
- Response time per request
- LLM calls per request
- Success/failure rates
- Tool usage patterns
- Memory growth

---

## Future Enhancements

### 1. Advanced Caching
```python
@lru_cache(maxsize=100)
def cached_llm_call(prompt_hash):
    ...
```

### 2. Streaming Responses
```python
async def stream_agent_decisions():
    for step in agent_loop():
        yield step
```

### 3. Multi-Agent System
```python
evaluation_agent = AgenticExecutor(eval_tools)
planning_agent = AgenticExecutor(planning_tools)
```

### 4. Vector Memory
```python
# Similarity search in student history
similar_students = find_similar(student_embedding)
```

### 5. Advanced Analytics
```python
# Track patterns across all students
cohort_analytics = analyze_cohort(all_students)
```

---

## Summary

CohortPulse AI is a production-ready, fully agentic educational system with:

✅ **Three-layer intelligence** (Agent + MCP + Tools)  
✅ **7 LLM-powered tools** with fallbacks  
✅ **Proper MCP integration** (stdio transport)  
✅ **Memory-driven personalization**  
✅ **Full transparency** (reasoning traces)  
✅ **Production features** (error handling, rate limiting)

The system represents a complete implementation of an intelligent, adaptive, context-aware educational AI.
