from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq


def generate_answer(
    query: str,
    research_data: str,
    depth: str = "Standard Research",
    focus: str = "General Overview",
    feedback: str = ""
):

    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0.2
    )

    depth_instructions = {
        "Quick Research": """
        Provide a concise report with the most important findings.
        Focus on key facts and practical takeaways.
        """,

        "Standard Research": """
        Provide a well-structured report with explanations,
        important findings, evidence and practical insights.
        """,

        "Deep Research": """
        Provide a comprehensive research report.
        Explore multiple perspectives, relevant evidence,
        technical details, limitations, uncertainties,
        implications and areas requiring further investigation.
        """
    }

    selected_depth = depth_instructions.get(
        depth,
        depth_instructions["Standard Research"]
    )

    prompt = f"""
You are an expert research analyst working for
Smart Research Assistant 2.0.

RESEARCH QUESTION:
{query}

RESEARCH DEPTH:
{depth}

RESEARCH FOCUS:
{focus}

DEPTH INSTRUCTIONS:
{selected_depth}

WEB RESEARCH EVIDENCE:
{research_data}

PREVIOUS EVALUATION FEEDBACK:
{feedback if feedback else "No previous feedback. This is the initial research attempt."}

YOUR TASK:

1. Answer the research question directly.
2. Focus your analysis on the selected research focus.
3. Use the provided web evidence.
4. Do not invent statistics, facts or sources.
5. Distinguish established facts from interpretations.
6. Identify conflicting information where present.
7. Explain important developments and implications.
8. Clearly mention limitations and missing evidence.
9. Incorporate previous evaluation feedback when available.

REPORT STRUCTURE:

# Executive Summary

# Introduction

# Key Findings

# Detailed Analysis

# Evidence and Supporting Information

# Challenges and Limitations

# Future Outlook

# Conclusion

# Areas Requiring Further Research

IMPORTANT:
- Keep the report relevant to the question.
- Do not pretend unsupported claims are verified.
- Do not fabricate citations.
- If evidence is insufficient, clearly acknowledge it.
"""

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    return response.content