from langgraph.graph import StateGraph, START, END

from agents.research_state import ResearchState
from agents.search_agent import search_web
from agents.answer_agent import generate_answer
from agents.reflection_agent import reflect_on_answer


# STEP 1: SEARCH NODE
def search_node(state: ResearchState):

    depth_limits = {
        "Quick Research": 3,
        "Standard Research": 5,
        "Deep Research": 8
    }

    max_results = state.get("max_sources") or depth_limits.get(
    state.get("research_depth", "Standard Research"),
    5
)
    

    result = search_web(
        query=state["query"],
        max_results=max_results,
        focus=state.get("research_focus", "General Overview")
    )

    return {
        "research_data": result["research_data"],
        "sources": result["sources"],
        "source_details": result["source_details"],
        "attempts": state.get("attempts", 0) + 1
    }


# STEP 2: ANSWER NODE
def answer_node(state: ResearchState):

    answer = generate_answer(
        query=state["query"],
        research_data=state["research_data"],
        depth=state.get("research_depth", "Standard Research"),
        focus=state.get("research_focus", "General Overview"),
        feedback=state.get("feedback", "")
    )

    return {
        "messages": state.get("messages", []) + [answer]
    }


# STEP 3: REFLECTION NODE
def reflection_node(state: ResearchState):

    answer = state["messages"][-1]

    evaluation = reflect_on_answer(
        query=state["query"],
        answer=answer
    )

    return {
        "reflection": (
            f"QUALITY SCORE: {evaluation['quality_score']}/10\n"
            f"VERDICT: {evaluation['verdict']}"
        ),
        "quality_score": evaluation["quality_score"],
        "strengths": evaluation["strengths"],
        "weaknesses": evaluation["weaknesses"],
        "improvements": evaluation["improvements"],
        "verdict": evaluation["verdict"],
        "feedback": evaluation["feedback"],
        "is_complete": evaluation["verdict"] == "COMPLETE"
    }


# STEP 4: DECISION NODE
def should_continue(state: ResearchState):

    if state["is_complete"]:
        return "end"

    if state["attempts"] >= 2:
        return "end"

    return "search"


# STEP 5: BUILD LANGGRAPH WORKFLOW
def build_research_graph():

    workflow = StateGraph(ResearchState)

    workflow.add_node("search", search_node)
    workflow.add_node("answer", answer_node)
    workflow.add_node("reflection", reflection_node)

    workflow.add_edge(START, "search")

    workflow.add_edge("search", "answer")

    workflow.add_edge("answer", "reflection")

    workflow.add_conditional_edges(
        "reflection",
        should_continue,
        {
            "end": END,
            "search": "search"
        }
    )

    return workflow.compile()


# COMPILE RESEARCH AGENT
research_agent = build_research_graph()