from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
import json


def reflect_on_answer(query: str, answer: str):

    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0
    )

    prompt = f"""
You are the senior research quality evaluator
for Smart Research Assistant 2.0.

Research question:
{query}

Generated research report:
{answer}

Evaluate the report carefully.

Consider:
1. Relevance to the research question.
2. Accuracy and evidence quality.
3. Completeness and depth.
4. Clarity and organization.
5. Missing information.
6. Unsupported claims.
7. Conflicting evidence and uncertainty.

Return ONLY valid JSON using this exact structure:

{{
    "quality_score": 8,
    "strengths": [
        "Strength of the report"
    ],
    "weaknesses": [
        "Weakness that needs improvement"
    ],
    "improvements": [
        "Specific improvement required"
    ],
    "verdict": "COMPLETE",
    "feedback": "Detailed instructions for improving the report"
}}

Rules:
- quality_score must be an integer from 1 to 10.
- verdict must be COMPLETE or NEEDS IMPROVEMENT.
- Choose COMPLETE only when the report adequately answers
  the question using the available evidence.
- Do not reward unsupported claims.
- Be strict and objective.
- If the report needs improvement, provide actionable feedback.
- Return JSON only. Do not include Markdown code fences.
"""

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    try:
        evaluation = json.loads(response.content)

        score = max(
            1,
            min(10, int(evaluation["quality_score"]))
        )

        verdict = evaluation["verdict"].upper()

        if verdict not in ["COMPLETE", "NEEDS IMPROVEMENT"]:
            raise ValueError("Invalid verdict")

        return {
            "quality_score": score,
            "strengths": evaluation["strengths"],
            "weaknesses": evaluation["weaknesses"],
            "improvements": evaluation["improvements"],
            "verdict": verdict,
            "feedback": evaluation["feedback"]
        }

    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        return {
            "quality_score": 5,
            "strengths": [],
            "weaknesses": ["The quality evaluation could not be parsed."],
            "improvements": ["Review the research report manually."],
            "verdict": "NEEDS IMPROVEMENT",
            "feedback": "The evaluation format was invalid. Recheck the report."
        }