
import json
import re

from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq

from agents.search_agent import search_web
from agents.research_service import configure_api_keys


# ============================================================
# 1. EXTRACT JSON FROM AI RESPONSE
# ============================================================

def extract_json_object(text):
    """Extract a valid JSON object from an AI response."""

    if not text:
        raise ValueError("The AI returned an empty response.")

    text = str(text).strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )
    text = re.sub(r"\s*```$", "", text)

    start = text.find("{")

    if start == -1:
        raise ValueError("No JSON object was found.")

    depth = 0
    in_string = False
    escaped = False
    end = None

    for index in range(start, len(text)):
        char = text[index]

        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        else:
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1

                if depth == 0:
                    end = index + 1
                    break

    if end is None:
        raise ValueError("The AI returned incomplete JSON.")

    json_text = text[start:end]

    json_text = re.sub(
        r",\s*([}\]])",
        r"\1",
        json_text
    )

    return json.loads(json_text)


# ============================================================
# 2. REPAIR INVALID JSON
# ============================================================

def repair_json(llm, broken_response):

    prompt = f"""
You are a JSON repair system.

Convert the following response into a valid knowledge graph JSON object.

Requirements:
- Return ONLY valid JSON.
- Preserve all available nodes and relationships.
- Do not invent unsupported information.
- If information is missing, use empty arrays.
- Never return an empty object.

Required structure:

{{
    "central_node": "main_topic",
    "nodes": [],
    "edges": []
}}

Original response:

{broken_response}
"""

    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    return extract_json_object(response.content)


# ============================================================
# 3. VALIDATE AND CLEAN GRAPH
# ============================================================

def validate_graph(graph_data, sources):

    if not isinstance(graph_data, dict):
        raise ValueError("Expected a JSON graph object.")

    raw_nodes = graph_data.get("nodes", [])
    raw_edges = graph_data.get("edges", [])

    if not isinstance(raw_nodes, list):
        raise ValueError("Graph nodes must be a list.")

    if not isinstance(raw_edges, list):
        raw_edges = []

    cleaned_nodes = []
    seen_ids = set()

    for node in raw_nodes:

        if not isinstance(node, dict):
            continue

        node_id = str(node.get("id", "")).strip()
        label = str(node.get("label", "")).strip()

        if not node_id or not label:
            continue

        if node_id in seen_ids:
            continue

        seen_ids.add(node_id)

        cleaned_nodes.append({
            "id": node_id,
            "label": label,
            "type": str(
                node.get("type", "concept")
            ).strip() or "concept",
            "description": str(
                node.get("description", "")
            ).strip()
        })

    if not cleaned_nodes:
        raise ValueError(
            "The AI returned no valid graph nodes."
        )

    valid_ids = {
        node["id"] for node in cleaned_nodes
    }

    central_node = str(
        graph_data.get("central_node", "")
    ).strip()

    if central_node not in valid_ids:
        central_node = cleaned_nodes[0]["id"]

    for node in cleaned_nodes:
        if node["id"] == central_node:
            node["type"] = "central"

    cleaned_edges = []
    seen_edges = set()

    for edge in raw_edges:

        if not isinstance(edge, dict):
            continue

        source = str(edge.get("source", "")).strip()
        target = str(edge.get("target", "")).strip()
        relation = str(
            edge.get("relation", "related to")
        ).strip() or "related to"

        if source not in valid_ids:
            continue

        if target not in valid_ids:
            continue

        if source == target:
            continue

        edge_key = (source, target, relation)

        if edge_key in seen_edges:
            continue

        seen_edges.add(edge_key)

        cleaned_edges.append({
            "source": source,
            "target": target,
            "relation": relation
        })

    if not cleaned_edges and len(cleaned_nodes) > 1:

        for node in cleaned_nodes:

            if node["id"] == central_node:
                continue

            cleaned_edges.append({
                "source": central_node,
                "target": node["id"],
                "relation": "includes"
            })

    return {
        "central_node": central_node,
        "nodes": cleaned_nodes,
        "edges": cleaned_edges,
        "sources": sources if isinstance(sources, list) else []
    }


# ============================================================
# 4. GENERATE DYNAMIC KNOWLEDGE GRAPH
# ============================================================

def generate_knowledge_graph(query: str):

    query = query.strip()

    if not query:
        raise ValueError("Please enter a research topic.")

    # Configure API keys.
    configure_api_keys()

    # Search for topic-specific evidence.
    search_results = search_web(
        query,
        max_results=8,
        focus="Concepts, technologies, components, and relationships"
    )

    if not isinstance(search_results, dict):
        raise ValueError(
            "Unexpected response from the research search."
        )

    research_data = search_results.get(
        "research_data", ""
    )

    source_details = search_results.get(
        "source_details", []
    )

    sources = search_results.get(
        "sources", []
    )

    if not isinstance(research_data, str) or not research_data.strip():
        raise ValueError(
            "No research evidence was returned by Tavily."
        )

    if not isinstance(source_details, list):
        source_details = []

    if not isinstance(sources, list):
        sources = []

    source_details = [
        source for source in source_details
        if isinstance(source, dict)
    ]

    if not sources:
        sources = [
            source.get("url")
            for source in source_details
            if source.get("url")
        ]

    print("\n--- KNOWLEDGE GRAPH DIAGNOSTICS ---")
    print("Research data length:", len(research_data))
    print("Sources found:", len(sources))
    print("Source details:", len(source_details))
    print("--- END DIAGNOSTICS ---\n")

    # Initialize Groq.
    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        temperature=0
    )

    prompt = f"""
You are an expert knowledge graph generation system.

USER TOPIC:
{query}

RESEARCH EVIDENCE:
{research_data}

TASK:
Create a detailed knowledge graph specifically about the
user's topic using the research evidence.

REQUIREMENTS:

1. Create one central node.
2. Generate approximately 20 to 35 meaningful nodes when
   supported by the evidence.
3. Include technologies, concepts, components, methods,
   applications and dependencies.
4. Create meaningful relationships between nodes.
5. Connect major branches to the central node.
6. Connect related concepts where evidence supports them.
7. Do not invent unsupported facts or relationships.
8. Give every node a unique ID.
9. Every edge must reference existing node IDs.
10. Every node must have a useful description.
11. Avoid duplicate nodes and relationships.
12. Return valid JSON only.
13. Do not return an empty object or empty nodes list.
14. If evidence is limited, return fewer reliable nodes
    rather than inventing information.

NODE TYPES:
- central
- technology
- concept
- component
- application
- method
- platform

RETURN ONLY THIS JSON STRUCTURE:

{{
    "central_node": "main_topic",
    "nodes": [
        {{
            "id": "main_topic",
            "label": "Main Topic",
            "type": "central",
            "description": "Description of the main topic."
        }}
    ],
    "edges": [
        {{
            "source": "main_topic",
            "target": "related_concept",
            "relation": "includes"
        }}
    ]
}}
"""

    # Ask Groq to generate the graph.
    response = llm.invoke([
        HumanMessage(content=prompt)
    ])

    print("\n--- GROQ RESPONSE ---")
    print(repr(response.content))
    print("Groq metadata:", response.response_metadata)
    print("Groq usage:", response.usage_metadata)
    print("--- END GROQ RESPONSE ---\n")

    # Parse the response.
    try:
        graph_data = extract_json_object(
            response.content
        )

    except (ValueError, json.JSONDecodeError):

        graph_data = repair_json(
            llm,
            response.content
        )

    # Retry if Groq returns an empty graph.
    if not isinstance(graph_data, dict) or not graph_data.get("nodes"):

        retry_prompt = f"""
Create a valid knowledge graph about:

{query}

Use this research evidence:

{research_data}

Return ONLY valid JSON.
Do not return an empty object.
Include a central node, relevant nodes, and relationships.

Required structure:

{{
    "central_node": "main_topic",
    "nodes": [
        {{
            "id": "main_topic",
            "label": "Main Topic",
            "type": "central",
            "description": "Main topic description."
        }}
    ],
    "edges": []
}}
"""

        retry_response = llm.invoke([
            HumanMessage(content=retry_prompt)
        ])

        print("\n--- GROQ RETRY RESPONSE ---")
        print(repr(retry_response.content))
        print("--- END RETRY RESPONSE ---\n")

        graph_data = extract_json_object(
            retry_response.content
        )

    # Validate and return the final graph.
    return validate_graph(
        graph_data,
        sources
    )
