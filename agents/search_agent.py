from langchain_tavily import TavilySearch


def search_web(
    query: str,
    max_results: int = 5,
    focus: str = "General Overview"
):

    focused_query = query

    if focus and focus != "General Overview":
        focused_query = f"{query} with focus on {focus}"

    search_tool = TavilySearch(
        max_results=max_results
    )

    results = search_tool.invoke({
        "query": focused_query
    })

    if isinstance(results, dict):
        items = results.get("results", [])

    elif isinstance(results, list):
        items = results

    else:
        items = []

    source_details = []
    seen_urls = set()

    for item in items:

        if not isinstance(item, dict):
            continue

        url = item.get("url")

        if not url or url in seen_urls:
            continue

        seen_urls.add(url)

        source_details.append({
            "title": item.get("title", "Untitled Source"),
            "url": url,
            "content": item.get("content", ""),
            "score": item.get("score")
        })

    research_data = "\n\n".join(
        f"Source: {source['title']}\n"
        f"URL: {source['url']}\n"
        f"Evidence: {source['content']}"
        for source in source_details
    )

    sources = [
        source["url"]
        for source in source_details
    ]

    return {
        "research_data": research_data,
        "sources": sources,
        "source_details": source_details
    }