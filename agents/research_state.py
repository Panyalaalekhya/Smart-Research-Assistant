
from typing import TypedDict, List


class ResearchState(TypedDict):

    # Original research request
    query: str

    # Research configuration
    research_depth: str
    research_focus: str
    max_sources: int

    # Web search results
    research_data: str
    sources: List[str]
    source_details: List[dict]

    # AI-generated research
    messages: List[str]

    # Reflection and quality evaluation
    reflection: str
    quality_score: int
    strengths: List[str]
    weaknesses: List[str]
    improvements: List[str]
    verdict: str

    # Research improvement cycle
    feedback: str
    is_complete: bool
    attempts: int
