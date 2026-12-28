
import json
import re

from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq

from agents.search_agent import search_web
from agents.research_service import configure_api_keys


def extract_json_object(text):

    if not text:
        raise ValueError("Groq returned an empty response.")

    text = text.strip()

    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("No valid JSON object found.")

    return json.loads(text[start:end + 1])


def analyze_research_gaps(topic: str):

    topic = topic.strip()

    if not topic:
        raise ValueError("Please enter a research topic.")

    configure_api_keys()

    # Gather evidence using the existing Tavily search agent.
    search_results = search_web(
        topic,
        max_results=8,
        focus="Research limitations, unanswered questions, evidence gaps, and future research"
    )

    research_data = search_results.get("research_data", "")
    sources = search_results.get("source_details", [])

    if not research_data.strip():
        raise ValueError("No research evidence was found for this topic.")

    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0
    )

    prompt = f"""
You are an expert research analyst.

Analyze the research evidence below and identify genuine
research gaps for the given topic.

TOPIC:
{topic}

RESEARCH EVIDENCE:
{research_data[:14000]}

Return ONLY valid JSON using this exact structure:

{{
    "topic": "{topic}",
    "summary": "Brief summary of the existing research",
    "unanswered_questions": [
        "Question 1",
        "Question 2"
    ],
    "evidence_gaps": [
        "Evidence gap 1",
        "Evidence gap 2"
    ],
    "unexplored_areas": [
        "Area 1",
        "Area 2"
    ],
    "contradictions": [
        "Contradiction or conflicting finding"
    ],
    "future_opportunities": [
        "Future research opportunity 1",
        "Future research opportunity 2"
    ],
    "recommendations": [
        "Recommended research step 1",
        "Recommended research step 2"
    ]
}}

Important:
- Base your analysis on the supplied evidence.
- Do not invent studies or findings.
- If no contradiction is identified, return an empty list.
- Distinguish confirmed gaps from possible research opportunities.
- Keep findings specific to the topic.
- Return concise, useful points.
"""

    response = llm.invoke([HumanMessage(content=prompt)])

    result = extract_json_object(response.content)

    required_fields = [
        "summary",
        "unanswered_questions",
        "evidence_gaps",
        "unexplored_areas",
        "contradictions",
        "future_opportunities",
        "recommendations"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(f"AI response is missing: {field}")

    result["sources"] = sources

    return result
