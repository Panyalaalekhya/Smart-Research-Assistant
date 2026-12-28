
import streamlit as st
from pyvis.network import Network
import streamlit.components.v1 as components
import traceback

from agents.knowledge_graph_service import generate_knowledge_graph


def render_knowledge_graph():

    # --------------------------------------------------
    # PAGE HEADER
    # --------------------------------------------------

    st.markdown(
        """
        <p style="color:#A78BFA; font-weight:600; letter-spacing:2px;">
            KNOWLEDGE INTELLIGENCE
        </p>
        <h1>🕸️ Dynamic Knowledge Graph</h1>
        <p style="color:#94A3B8;">
            Transform any research topic into an interactive
            network of concepts, technologies, and relationships.
        </p>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    # --------------------------------------------------
    # TOPIC INPUT
    # --------------------------------------------------

    query = st.text_area(
        "Enter your research topic",
        placeholder=(
            "Example: Databricks Streaming Architecture\n"
            "Example: AI Applications in Cybersecurity\n"
            "Example: Generative AI and Large Language Models"
        ),
        height=100,
        key="knowledge_graph_query"
    )

    col1, col2 = st.columns(2)

    with col1:
        generate_button = st.button(
            "🚀 Generate Knowledge Graph",
            use_container_width=True,
            type="primary"
        )

    with col2:
        clear_button = st.button(
            "🗑️ Clear Graph",
            use_container_width=True
        )

    # --------------------------------------------------
    # CLEAR GRAPH
    # --------------------------------------------------

    if clear_button:

        st.session_state.pop(
            "generated_knowledge_graph",
            None
        )

        st.rerun()

    # --------------------------------------------------
    # GENERATE GRAPH
    # --------------------------------------------------

    if generate_button:

        if not query.strip():

            st.warning("Please enter a research topic.")

        else:

            try:

                with st.spinner(
                    "Researching your topic and building its knowledge graph..."
                ):

                    graph_data = generate_knowledge_graph(
                        query.strip()
                    )

                    st.session_state[
                        "generated_knowledge_graph"
                    ] = graph_data

                    st.success(
                        "Knowledge graph generated successfully!"
                    )

            except Exception as error:

                st.error(
                    f"Knowledge Graph generation failed: {error}"
                )

                with st.expander(
                    "View technical error details"
                ):

                    st.code(
                        traceback.format_exc(),
                        language="python"
                    )

    # --------------------------------------------------
    # DISPLAY GRAPH
    # --------------------------------------------------

    graph_data = st.session_state.get(
        "generated_knowledge_graph"
    )

    if not graph_data:

        st.info(
            "Enter a topic above and click Generate Knowledge Graph "
            "to explore its concepts and relationships."
        )

        return

    nodes = graph_data.get("nodes", [])
    edges = graph_data.get("edges", [])
    sources = graph_data.get("sources", [])

    # Protect against empty graph data.
    if not nodes:

        st.warning(
            "No concepts were generated. Please try another topic."
        )

        return

    # --------------------------------------------------
    # GRAPH METRICS
    # --------------------------------------------------

    branch_count = sum(
        1 for node in nodes
        if node.get("type") != "central"
    )

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric(
            "Total Concepts",
            len(nodes)
        )

    with metric2:
        st.metric(
            "Relationships",
            len(edges)
        )

    with metric3:
        st.metric(
            "Knowledge Branches",
            branch_count
        )

    st.divider()

    # --------------------------------------------------
    # INTERACTIVE PYVIS GRAPH
    # --------------------------------------------------

    st.subheader("Interactive Knowledge Network")

    st.caption(
        "Drag nodes to rearrange the graph. Zoom in and out, "
        "and hover over nodes to view their descriptions."
    )

    net = Network(
        height="700px",
        width="100%",
        bgcolor="#0B1020",
        font_color="#E2E8F0",
        directed=True,
        notebook=False,
        cdn_resources="in_line"
    )

    # Node colors based on node type.
    node_colors = {
        "central": "#A78BFA",
        "technology": "#38BDF8",
        "concept": "#34D399",
        "component": "#FBBF24",
        "application": "#F472B6",
        "method": "#FB923C",
        "platform": "#818CF8"
    }

    # Add nodes.
    for node in nodes:

        node_id = str(node.get("id", ""))
        label = str(node.get("label", node_id))
        node_type = str(
            node.get("type", "concept")
        ).lower()

        description = str(
            node.get("description", "")
        )

        if not node_id:
            continue

        color = node_colors.get(
            node_type,
            "#94A3B8"
        )

        is_central = node_type == "central"

        net.add_node(
            node_id,
            label=label,
            title=description or label,
            color=color,
            size=38 if is_central else 23,
            font={
                "color": "#F8FAFC",
                "size": 18 if is_central else 14,
                "face": "Arial"
            },
            borderWidth=3 if is_central else 1
        )

    # Add relationships.
    valid_node_ids = {
        str(node.get("id", ""))
        for node in nodes
    }

    for edge in edges:

        source = str(edge.get("source", ""))
        target = str(edge.get("target", ""))
        relation = str(
            edge.get("relation", "related to")
        )

        if source not in valid_node_ids:
            continue

        if target not in valid_node_ids:
            continue

        if source == target:
            continue

        net.add_edge(
            source,
            target,
            label=relation,
            color="#64748B",
            width=1.5,
            arrows="to",
            font={
                "color": "#CBD5E1",
                "size": 10,
                "align": "middle"
            }
        )

    # Graph physics and interaction settings.
    net.set_options(
        """
        {
            "nodes": {
                "shape": "dot",
                "scaling": {
                    "min": 15,
                    "max": 45
                }
            },
            "edges": {
                "smooth": {
                    "type": "dynamic"
                }
            },
            "physics": {
                "enabled": true,
                "barnesHut": {
                    "gravitationalConstant": -5000,
                    "centralGravity": 0.25,
                    "springLength": 180,
                    "springConstant": 0.04,
                    "damping": 0.15
                },
                "stabilization": {
                    "enabled": true,
                    "iterations": 150
                }
            },
            "interaction": {
                "hover": true,
                "tooltipDelay": 150,
                "navigationButtons": true,
                "keyboard": true,
                "multiselect": true
            }
        }
        """
    )

    # Render graph.
    graph_html = net.generate_html()

    components.html(
        graph_html,
        height=730,
        scrolling=True
    )

    # --------------------------------------------------
    # NODE EXPLORER
    # --------------------------------------------------

    st.divider()

    st.subheader("🔎 Explore Individual Concepts")

    node_labels = {
        node["id"]: node["label"]
        for node in nodes
        if node.get("id") and node.get("label")
    }

    if node_labels:

        selected_node = st.selectbox(
            "Select a concept",
            options=list(node_labels.keys()),
            format_func=lambda node_id: node_labels[node_id]
        )

        selected_data = next(
            (
                node for node in nodes
                if node.get("id") == selected_node
            ),
            None
        )

        if selected_data:

            st.markdown(
                f"### {selected_data.get('label', 'Concept')}"
            )

            st.write(
                selected_data.get(
                    "description",
                    "No description available."
                )
            )

            st.caption(
                f"Category: {selected_data.get('type', 'concept').title()}"
            )

            # Find relationships involving selected node.
            related_edges = [
                edge for edge in edges
                if (
                    edge.get("source") == selected_node
                    or edge.get("target") == selected_node
                )
            ]

            st.markdown("**Connected Concepts**")

            if related_edges:

                for edge in related_edges:

                    source_label = node_labels.get(
                        edge.get("source"),
                        edge.get("source")
                    )

                    target_label = node_labels.get(
                        edge.get("target"),
                        edge.get("target")
                    )

                    relation = edge.get(
                        "relation",
                        "related to"
                    )

                    st.write(
                        f"• {source_label} "
                        f"— *{relation}* → "
                        f"{target_label}"
                    )

            else:

                st.caption(
                    "No relationships are available for this concept."
                )

    # --------------------------------------------------
    # RESEARCH SOURCES
    # --------------------------------------------------

    st.divider()

    with st.expander("📚 Research Sources"):

        if sources:

            for index, source in enumerate(sources, start=1):

                if isinstance(source, dict):

                    title = source.get(
                        "title",
                        "Research Source"
                    )

                    url = source.get("url", "")

                else:

                    title = f"Research Source {index}"
                    url = str(source)

                if url:

                    st.markdown(
                        f"{index}. [{title}]({url})"
                    )

        else:

            st.caption(
                "No source links were returned."
            )
