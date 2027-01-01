from langchain.tools import tool
from pydantic import BaseModel, Field
from langchain_tavily import TavilySearch
from dotenv import load_dotenv
from exa_py import Exa
import os

load_dotenv()

exa = Exa(os.environ["EXA_API_KEY"])

# tavily_search = TavilySearch(
#     max_results=5, topic="general", include_answer=True, search_depth="advanced")


class WebResearch(BaseModel):
    query: str = Field(
        description="User Query to get the real-time search results")
    # sources: list[str] = Field(
    #     description="List of sources which were used to do the research")
    # researchResults: str = Field("All the Research Content")


@tool(args_schema=WebResearch)
def webResearch(query: str):
    """Search the web for current information on a topic.
    Use a full, descriptive question, not just keywords."""
    try:
        res = exa.search(query, num_results=5, contents={
                         "highlights": {"max_characters": 800}})
    except Exception as e:
        return f"Search failed: {e}"
    if not res.results:
        return "No results found."
    return "\n\n".join(
        f"Title: {r.title}\nURL: {r.url}\n" + "\n".join(r.highlights or [])
        for r in res.results
    )
