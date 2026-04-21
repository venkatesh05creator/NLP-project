# How Tool Calling Actually Works

## The Deep Dive: Tool Call Mechanism

### **1. LLM Generates Tool Call Instructions**

When you invoke the agent with a document, here's what happens **inside the LLM**:

```
USER INPUT:
"Classify and validate this document: [document text]"

↓

GEMINI LLM RECEIVES:
- The user input
- System prompt (agent instructions)
- List of available tools with descriptions
- Tool schemas (function signatures)

↓

GEMINI THINKS & RESPONDS:
Instead of returning text, Gemini returns structured JSON:

{
  "type": "tool_call",
  "tool_name": "classify_document_tool",
  "tool_input": {
    "text": "[the document text]"
  }
}
```

**Key Point:** The LLM doesn't execute code. It just returns **instructions** saying "call this tool with this data."

---

### **2. AgentExecutor Intercepts the Tool Call**

The `AgentExecutor` watches the LLM output:

```python
response = llm.invoke(prompt_with_tools)
# Response contains tool_call JSON

if response.tool_calls:
    # Tool call detected!
    for tool_call in response.tool_calls:
        tool_name = tool_call["tool"]
        tool_args = tool_call["args"]

        # Find the actual tool function
        tool_func = tools_dict[tool_name]

        # EXECUTE IT
        result = tool_func(**tool_args)
```

---

### **3. Tool Execution Happens**

```python
# The actual Python function gets called
result = classify_document_tool(text="[document text]")

# Inside classify_document_tool:
# 1. Creates a temporary LLM instance
# 2. Sends a classification prompt to Gemini
# 3. Gets back: "TYPE: Resume\nCONFIDENCE: 85"
# 4. Returns that result as a string
```

---

### **4. Result Goes Back to Agent**

```python
tool_result = "TYPE: Resume\nCONFIDENCE: 85"

# AgentExecutor adds this to the conversation history
# Message flow:
# Agent: "I will call classify_document_tool"
# ↓
# System: "Tool result: TYPE: Resume\nCONFIDENCE: 85"
# ↓
# Agent reads this and thinks about next step
```

---

### **5. Agent Decides Next Action**

```
Agent reads: "The document is a Resume"

Agent thinks: "Now I need to validate it as a resume"

Agent responds with NEW tool call:
{
  "type": "tool_call",
  "tool_name": "validate_resume_tool",
  "tool_input": {
    "text": "[the document text]"
  }
}
```

The loop repeats!

---

## Complete Flow with Code

### **Step 1: Agent Initialization**

```python
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_google_genai import ChatGoogleGenerativeAI

# Tools list
tools = [classify_document_tool, validate_resume_tool, ...]

# Gemini knows about these tools
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# Create agent
agent = create_tool_calling_agent(llm, tools, prompt)

# Create executor
executor = AgentExecutor.from_agent_and_tools(
    agent=agent,
    tools=tools
)
```

---

### **Step 2: User Invokes**

```python
result = executor.invoke({
    "input": "Classify and validate this document: [text]"
})
```

---

### **Step 3: Inside AgentExecutor.invoke()**

```
1. Format the input with the system prompt + tools description

2. LOOP until agent says "stop":

   a) Call LLM:
      response = llm.invoke(prompt_with_history)

   b) Check if LLM wants to call a tool:
      if "tool_calls" in response:

          for each tool_call:
              - Get tool name: "classify_document_tool"
              - Get tool args: {"text": "..."}
              - Find the actual function
              - EXECUTE: func(**args)
              - Get result
              - Add to conversation history:
                "Tool <name> returned: <result>"

   c) If no tool calls:
      # Agent is done, return final answer
      return response

3. Return agent's final output
```

---

## Actual LLM Communication

### **What Gemini Receives**

```
SYSTEM MESSAGE:
"You are a document validation master agent.
You have access to these tools:
- classify_document_tool(text: str) → str
  Description: Classify document type
- validate_resume_tool(text: str) → str
  Description: Validate a resume document
[... more tools ...]
When you want to use a tool, respond with:
<tool_call>
tool_name: classify_document_tool
tool_input: {"text": "..."}
</tool_call>"

USER MESSAGE:
"Classify and validate this document:
[full document text here]"

CONVERSATION HISTORY:
(first message, so empty)
```

### **What Gemini Responds**

```
GEMINI RESPONSE:
"I will help you classify and validate this document.

<tool_call>
tool_name: classify_document_tool
tool_input: {"text": "[document text first 2000 chars]"}
</tool_call>"
```

---

### **AgentExecutor Parses & Acts**

```python
# Parse the response
tool_calls = parse_tool_calls(response)
# → [{"tool": "classify_document_tool", "args": {"text": "..."}}]

# Execute the tool
for tool_call in tool_calls:
    actual_function = tools_lookup["classify_document_tool"]
    tool_result = actual_function(text=tool_call["args"]["text"])
    # → "TYPE: Resume\nCONFIDENCE: 85"

    # Add to history
    messages.append({
        "role": "assistant",
        "content": "I will call classify_document_tool..."
    })
    messages.append({
        "role": "user",  # From system/tools perspective
        "content": f"Tool result: {tool_result}"
    })

# Loop again with updated history
response2 = llm.invoke(messages)
# Gemini now sees the classification result and decides next step
```

---

## Visual: Full Agent Loop

```
                          ┌──────────────────────┐
                          │   User Input         │
                          │ "Classify and        │
                          │  validate document"  │
                          └──────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │   Format Prompt + Tools Info    │
                    │   Send to Gemini LLM            │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │   Gemini Analyzes & Responds    │
                    │   "I'll call classify_tool"     │
                    │   (Returns tool_call JSON)      │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  AgentExecutor Detects Tool Call│
                    │  Extracts: tool_name, tool_args │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  EXECUTE Python Function        │
                    │  classify_document_tool(text)   │
                    │  → "TYPE: Resume..."            │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  Add Result to Conversation     │
                    │  "Tool returned: TYPE: Resume"  │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  Send Updated Prompt to Gemini  │
                    │  (Gemini now sees tool result)  │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  Gemini Responds Again          │
                    │  "Now I'll call validate_tool"  │
                    │  (Returns another tool_call)    │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  EXECUTE: validate_resume_tool()│
                    │  → "SCORE: 78, STRENGTHS: ..." │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  Add Result to Conversation     │
                    │  "Tool returned: SCORE: 78 ..."│
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  Send Updated Prompt to Gemini  │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  Gemini Responds:               │
                    │  "Here's your validation report"│
                    │  (NO tool call, just text)      │
                    └─────────────────────────────────┘
                                    │
                                    ▼
                    ┌─────────────────────────────────┐
                    │  AgentExecutor Detects: NO TOOL │
                    │  Agent Done! Return Final Answer│
                    └─────────────────────────────────┘
                                    │
                                    ▼
                          ┌──────────────────────┐
                          │   Return Result      │
                          │   to User            │
                          └──────────────────────┘
```

---

## Key Takeaways

1. **LLM Doesn't Execute Code** — It only returns instructions (JSON) saying "call this function"

2. **AgentExecutor is the Orchestrator** — It:
   - Parses LLM output for tool calls
   - Finds the actual Python function
   - Executes it
   - Feeds result back to LLM

3. **Conversation History Grows** — Each tool result gets added, so LLM can reason about it

4. **Loop Until Done** — Agent keeps looping until LLM says "I'm done" (no more tool calls)

5. **Tools are Just Functions** — They're decorated with `@tool`, making them callable by the executor

---

## Why This is Powerful

```python
# Simple: Hardcoded if-else
if doc_type == "Resume":
    validate_resume(text)

# Agentic: LLM decides
# ↓ LLM could call ANY tool based on context
# ↓ LLM can call tools in ANY order
# ↓ LLM can call tools MULTIPLE times
# ↓ LLM can decide to call a tool or stop
```

The agent has **flexibility** — it's not locked into a predetermined sequence.
