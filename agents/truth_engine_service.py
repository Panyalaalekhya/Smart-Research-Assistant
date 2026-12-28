import json
import re

from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq

from agents.search_agent import search_web
from agents.research_service import configure_api_keys


def verify_claim(claim: str):

    configure_api_keys()

    # Step 1: Collect web evidence
    search_results = search_web(
        query=claim,
        max_results=8,
        focus="Fact checking and evidence verification"
    )

    research_data = search_results["research_data"]
    sources = search_results["source_details"]

    if not sources:
        return {
            "claim": claim,
            "verdict": "UNVERIFIED",
            "confidence": "Low",
            "explanation": "No relevant web evidence was found.",
            "supporting_evidence": [],
            "contradicting_evidence": [],
            "limitations": [
                "Insufficient source material to verify this claim."
            ],
            "sources": []
        }

    # Step 2: Analyze evidence using Groq
    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0
    )

    prompt = f"""
You are an independent professional fact-checking analyst.

Investigate the following claim using ONLY the supplied evidence.

CLAIM:
{claim}

WEB EVIDENCE:
{research_data}

Your responsibilities:

1. Determine whether the evidence supports the claim.
2. Identify evidence that contradicts the claim.
3. Separate verified facts from assumptions.
4. Do not invent statistics, sources or information.
5. Consider the reliability and limitations of the evidence.
6. If evidence is insufficient or inconclusive, choose UNVERIFIED.
7. Do not treat a lack of contradictory evidence as proof.

Return ONLY valid JSON in this exact structure:

{{
    "verdict": "SUPPORTED",
    "confidence": "Medium",
    "explanation": "Detailed explanation of the verdict.",
    "supporting_evidence": [
        "Supporting finding"
    ],
    "contradicting_evidence": [
        "Contradicting finding"
    ],
    "limitations": [
        "Evidence limitation"
    ]
}}

Allowed verdicts:
SUPPORTED
DISPUTED
UNVERIFIED

Allowed confidence:
High
Medium
Low
"""

    response = llm.invoke([HumanMessage(content=prompt)])

    # Step 3: Parse AI response
    try:
        response_text = response.content.strip()

        response_text = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            response_text,
            flags=re.IGNORECASE
        )

        analysis = json.loads(response_text)

        verdict = analysis["verdict"].upper()

        if verdict not in [
            "SUPPORTED",
            "DISPUTED",
            "UNVERIFIED"
        ]:
            raise ValueError("Invalid verdict")

        confidence = analysis["confidence"].capitalize()

        if confidence not in ["High", "Medium", "Low"]:
            confidence = "Low"

        return {
            "claim": claim,
            "verdict": verdict,
            "confidence": confidence,
            "explanation": analysis["explanation"],
            "supporting_evidence": analysis["supporting_evidence"],
            "contradicting_evidence": analysis["contradicting_evidence"],
            "limitations": analysis["limitations"],
            "sources": sources
        }

    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        return {
            "claim": claim,
            "verdict": "UNVERIFIED",
            "confidence": "Low",
            "explanation": "The AI verification response could not be interpreted reliably.",
            "supporting_evidence": [],
            "contradicting_evidence": [],
            "limitations": [
                "The verification response was not in the expected format."
            ],
            "sources": sources
        }
