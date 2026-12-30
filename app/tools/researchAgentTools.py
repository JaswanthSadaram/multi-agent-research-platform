from langchain.tools import tool
from pydantic import BaseModel, Field
from langchain_tavily import TavilySearch
from dotenv import load_dotenv

load_dotenv()


tavily_search = TavilySearch(
    max_results=5, topic="general", include_answer=True, search_depth="advanced")


class WebResearch(BaseModel):
    query: str = Field(
        description="User Query to get the real-time search results")
    # sources: list[str] = Field(
    #     description="List of sources which were used to do the research")
    # researchResults: str = Field("All the Research Content")


@tool(args_schema=WebResearch)
def webResearch(query: str):
    """Use this tool to research about the topic."""
    webResult = tavily_search.invoke({"query": query})
    results = webResult.get("results", [])
    print(f"[webResearch] {query} -> {len(results)} results")
    if not results:
        return "No results found."
    return "\n\n".join(
        f"{r['title']}\n{r['url']}\n{r['content'][:1000]}" for r in results
    )
