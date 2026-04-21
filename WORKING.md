# How the Agent Works

## The Agent Workflow (Step-by-Step)

### **1. Tools are Defined**
```python
tools = [
    classify_document_tool,    # Classifies document type
    validate_resume_tool,      # Validates resumes
    validate_code_tool,        # Validates code docs
    validate_academic_tool,    # Validates academic docs
    validate_general_tool      # Validates general docs
]
```
These are **functions decorated with `@tool`** that the agent can call.

---

### **2. Agent Gets Instructions (System Prompt)**
```python
system_prompt = """You are a document validation master agent. Your task is to:
1. First, use the 'classify_document_tool' to determine what type of document this is
2. Based on the classification, use the appropriate validation tool:
   - Resume → validate_resume_tool
   - Code Document → validate_code_tool
   - Academic Document → validate_academic_tool
   - General Document → validate_general_tool
3. Return the validation results"""
```
This tells the agent **what to do and which tools it can use**.

---

### **3. Agent Loop Executes**

When you call:
```python
agent_executor.invoke({"input": "Classify and validate this document: [document text]"})
```

**Here's what happens internally:**

```
ITERATION 1:
┌─────────────────────────────────────────────────────────┐
│ Agent reads the prompt + system instructions            │
│ Thinks: "I need to classify first"                      │
│ Decision: Call classify_document_tool                   │
│                                                         │
│ LLM output: "I'll call classify_document_tool with [text]" │
└─────────────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────────────┐
│ AgentExecutor EXECUTES the tool:                       │
│ classify_document_tool("[text]")                        │
│                                                         │
│ Result: "TYPE: Resume\nCONFIDENCE: 85"                │
└─────────────────────────────────────────────────────────┘
        ↓ (Agent sees the result)

ITERATION 2:
┌─────────────────────────────────────────────────────────┐
│ Agent reads classification result                       │
│ Thinks: "It's a Resume, so I need to call               │
│          validate_resume_tool"                          │
│                                                         │
│ LLM output: "I'll call validate_resume_tool with [text]" │
└─────────────────────────────────────────────────────────┘
        ↓
┌─────────────────────────────────────────────────────────┐
│ AgentExecutor EXECUTES the tool:                       │
│ validate_resume_tool("[text]")                          │
│                                                         │
│ Result: "VALIDATION SCORE: 78                          │
│          STRENGTHS: [...]                              │
│          PROBLEMS FOUND: [...] etc"                    │
└─────────────────────────────────────────────────────────┘
        ↓ (Agent sees the result)

ITERATION 3:
┌─────────────────────────────────────────────────────────┐
│ Agent reads validation result                           │
│ Thinks: "I have all the info. Time to return the       │
│          final answer"                                  │
│                                                         │
│ LLM output: "Here's the final validation report: [...]"│
│ Status: STOP (no more tools needed)                    │
└─────────────────────────────────────────────────────────┘
        ↓

FINAL OUTPUT returned to user
```

---

### **4. Key Difference from Simple Routing**

**Before (Simple Routing):**
```python
# You manually decided the route
doc_type, conf = classify_document(text, llm)
if doc_type == "Resume":
    result = validate_resume(text, llm)
elif doc_type == "Code":
    result = validate_code(text, llm)
# etc...
```
✗ No AI decision-making. Just if-else statements.

**Now (True Agent):**
```python
# Agent DECIDES which tool to use
agent.invoke({"input": "Classify and validate..."})
```
✓ The **LLM itself decides** which tool to call next based on results from previous tools.

---

### **5. Why This is "Agentic"**

1. **Tool Use** — Agent can call functions (tools)
2. **Decision Loop** — Agent loops: think → call tool → observe result → decide next step
3. **Autonomy** — Agent isn't hardcoded to do step A then B. It *decides* based on context
4. **Reasoning** — Agent reasons: "The document is a Resume, so I should call validate_resume_tool"

---

### **6. In Your Case: Complete Flow**

```
User uploads document
        ↓
invoke() → Agent starts
        ↓
Agent: "I'll classify first" → calls classify_document_tool
        ↓
Result: "Resume"
        ↓
Agent: "It's a Resume, I'll validate it" → calls validate_resume_tool
        ↓
Result: Validation feedback
        ↓
Agent: "Done" → returns final report
```

The agent is **intelligent and reactive** — it responds to what it learns as it goes, not following a hardcoded script.

---

## Code Components

### **Tool Definition** (`@tool` decorator)
```python
@tool
def classify_document_tool(text: str) -> str:
    """Classify document type..."""
    # Function body
```
The `@tool` decorator tells LangChain this is a callable tool the agent can use.

### **Agent Creation** (`create_tool_calling_agent`)
```python
agent = create_tool_calling_agent(llm, tools, prompt)
```
- `llm` — The LLM that makes decisions (Gemini)
- `tools` — List of available tools
- `prompt` — Instructions for the agent

### **Agent Executor** (`AgentExecutor`)
```python
executor = AgentExecutor.from_agent_and_tools(
    agent=agent,
    tools=tools,
    verbose=False,
    handle_parsing_errors=True
)
```
This runs the agent loop, handling tool calls and error recovery.

### **Invocation**
```python
result = executor.invoke({"input": "Classify and validate this document: [text]"})
```
- **Input:** User's document
- **Output:** Agent's final response (classification + validation)

---

## For Your Viva Explanation

**Simple Version:**
> "The master agent is like a smart supervisor. It reads the document, decides what type it is, then picks the right specialist (tool) to validate it. The agent can reason and decide, not just follow if-else rules."

**Technical Version:**
> "We use LangChain's `create_tool_calling_agent` to create an agent that can autonomously decide which tools to call. The agent gets a prompt telling it to classify first, then validate based on the result. It loops through: thinking → tool call → observation → decision, until it has all the answers."
