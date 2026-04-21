"""Document validation agents using LangChain + Gemini with tool-based routing"""

import re
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


def get_llm(api_key):
    """Initialize Gemini LLM"""
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=api_key,
        temperature=0.3
    )


# ============================================
# TOOL FUNCTIONS
# ============================================

@tool
def classify_document_tool(text: str) -> str:
    """Classify document type into Resume, Code Document, Academic Document, or General Document.
    Returns the classified type and confidence score."""
    # Use first 2000 chars to keep cost low
    text_preview = text[:2000]

    prompt = f"""You are a document classifier. Classify the following document into ONE of these categories:
1. Resume
2. Code Document
3. Academic Document
4. General Document

Document preview:
{text_preview}

Respond in this exact format:
TYPE: [type name]
CONFIDENCE: [number 0-100]"""

    # Create temporary LLM for classification
    from langchain_google_genai import ChatGoogleGenerativeAI
    import os
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.3
    )

    response = llm.invoke(prompt)
    return response.content.strip()


@tool
def validate_resume_tool(text: str) -> str:
    """Validate a resume document. Check for contact info, skills, experience, grammar, and professional tone."""
    prompt = f"""You are an expert resume reviewer. Analyze this resume and provide feedback.

Resume:
{text[:3000]}

Provide your analysis in this exact format:

VALIDATION SCORE: [0-100]

STRENGTHS:
- [point 1]
- [point 2]
- [point 3]

PROBLEMS FOUND:
- [issue 1]
- [issue 2]
- [issue 3]

SUGGESTIONS TO IMPROVE:
- [suggestion 1]
- [suggestion 2]
- [suggestion 3]

CORRECTED SAMPLE:
[A short 2-3 sentence improved version of the strongest section]"""

    from langchain_google_genai import ChatGoogleGenerativeAI
    import os
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.3
    )

    response = llm.invoke(prompt)
    return response.content.strip()


@tool
def validate_code_tool(text: str) -> str:
    """Validate a code document. Check for comments, documentation, naming clarity, structure, and best practices."""
    prompt = f"""You are a code review expert. Analyze this code document for quality.

Code Document:
{text[:3000]}

Provide your analysis in this exact format:

VALIDATION SCORE: [0-100]

STRENGTHS:
- [point 1]
- [point 2]
- [point 3]

PROBLEMS FOUND:
- [issue 1]
- [issue 2]
- [issue 3]

SUGGESTIONS TO IMPROVE:
- [suggestion 1]
- [suggestion 2]
- [suggestion 3]

CORRECTED SAMPLE:
[A short improved code snippet or explanation]"""

    from langchain_google_genai import ChatGoogleGenerativeAI
    import os
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.3
    )

    response = llm.invoke(prompt)
    return response.content.strip()


@tool
def validate_academic_tool(text: str) -> str:
    """Validate an academic document. Check for title, abstract, conclusion, references, formal tone, and logical structure."""
    prompt = f"""You are an academic writing expert. Analyze this academic document.

Document:
{text[:3000]}

Provide your analysis in this exact format:

VALIDATION SCORE: [0-100]

STRENGTHS:
- [point 1]
- [point 2]
- [point 3]

PROBLEMS FOUND:
- [issue 1]
- [issue 2]
- [issue 3]

SUGGESTIONS TO IMPROVE:
- [suggestion 1]
- [suggestion 2]
- [suggestion 3]

CORRECTED SAMPLE:
[A short improved paragraph or abstract]"""

    from langchain_google_genai import ChatGoogleGenerativeAI
    import os
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.3
    )

    response = llm.invoke(prompt)
    return response.content.strip()


@tool
def validate_general_tool(text: str) -> str:
    """Validate a general document. Check for grammar, clarity, completeness, structure, and professional readability."""
    prompt = f"""You are a professional writing expert. Analyze this document for clarity and quality.

Document:
{text[:3000]}

Provide your analysis in this exact format:

VALIDATION SCORE: [0-100]

STRENGTHS:
- [point 1]
- [point 2]
- [point 3]

PROBLEMS FOUND:
- [issue 1]
- [issue 2]
- [issue 3]

SUGGESTIONS TO IMPROVE:
- [suggestion 1]
- [suggestion 2]
- [suggestion 3]

CORRECTED SAMPLE:
[A short improved excerpt]"""

    from langchain_google_genai import ChatGoogleGenerativeAI
    import os
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.3
    )

    response = llm.invoke(prompt)
    return response.content.strip()


# ============================================
# MASTER AGENT
# ============================================

def create_master_agent(llm):
    """Create the master agent with tool-calling capability"""
    tools = [
        classify_document_tool,
        validate_resume_tool,
        validate_code_tool,
        validate_academic_tool,
        validate_general_tool
    ]

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """You are a document validation master agent. Your task is to:
1. First, use the 'classify_document_tool' to determine what type of document this is
2. Based on the classification, use the appropriate validation tool:
   - Resume → validate_resume_tool
   - Code Document → validate_code_tool
   - Academic Document → validate_academic_tool
   - General Document → validate_general_tool
3. Return the validation results

Be methodical and always classify first before validating."""
        ),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor.from_agent_and_tools(
        agent=agent,
        tools=tools,
        verbose=False,
        handle_parsing_errors=True
    )


# ============================================
# PUBLIC API
# ============================================

def validate_document(text, llm):
    """Main entry point: classify and validate document using master agent"""
    agent_executor = create_master_agent(llm)
    result = agent_executor.invoke({"input": f"Classify and validate this document:\n\n{text}"})
    return parse_agent_output(result["output"])


# ============================================
# RESPONSE PARSER
# ============================================

def parse_validation_response(response_text):
    """Parse structured response from validator agents"""
    result = {
        "score": 0,
        "strengths": [],
        "problems": [],
        "suggestions": [],
        "sample": ""
    }

    # Extract score
    score_match = re.search(r'VALIDATION SCORE:\s*(\d+)', response_text)
    if score_match:
        result["score"] = int(score_match.group(1))

    # Extract sections
    sections = {
        "STRENGTHS": "strengths",
        "PROBLEMS FOUND": "problems",
        "SUGGESTIONS TO IMPROVE": "suggestions",
        "CORRECTED SAMPLE": "sample"
    }

    for section_header, result_key in sections.items():
        pattern = f'{section_header}:\n(.*?)(?:\n\n|$)'
        match = re.search(pattern, response_text, re.DOTALL)
        if match:
            content = match.group(1).strip()
            if result_key == "sample":
                result[result_key] = content
            else:
                # Parse bullet points
                bullets = re.findall(r'[-•]\s*(.*?)(?:\n|$)', content)
                result[result_key] = [b.strip() for b in bullets if b.strip()]

    return result


def parse_agent_output(agent_output):
    """Parse agent output and extract classification + validation"""
    result = {
        "doc_type": "General Document",
        "confidence": 50,
        "score": 0,
        "strengths": [],
        "problems": [],
        "suggestions": [],
        "sample": ""
    }

    # Extract TYPE and CONFIDENCE from output
    if "TYPE:" in agent_output:
        type_match = re.search(r'TYPE:\s*([^\n]+)', agent_output)
        if type_match:
            result["doc_type"] = type_match.group(1).strip()

    if "CONFIDENCE:" in agent_output:
        conf_match = re.search(r'CONFIDENCE:\s*(\d+)', agent_output)
        if conf_match:
            result["confidence"] = int(conf_match.group(1))

    # Parse validation response
    parsed = parse_validation_response(agent_output)
    result.update(parsed)

    return result
