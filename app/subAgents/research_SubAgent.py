from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from pydantic import BaseModel, Field
from tools.researchAgentTools import webResearch
from dotenv import load_dotenv
from promptTemplates.promptTemplates import researchTemplates
from langchain.chat_models import init_chat_model
from middlewares.middleware import log_agent_start, log_model_start, log_model_end, log_agent_end, block_bad_requests
from langchain.agents.middleware import ToolCallLimitMiddleware

load_dotenv()

model = init_chat_model(model="groq:openai/gpt-oss-120b",
                        max_retries=3, max_tokens=1500,
                        reasoning_effort="low")
researchAgent = create_agent(
    model=model,
    tools=[webResearch],
    system_prompt="""You are a research agent. 
    - You need to use the available tools and research about the requested topic. 
    - Report the key facts, numbers and source URLs in under 500 words.
    - Incase of ambiguity, return your assumptions or report whats unclear.
    - Incase if you are not able to utilize any tools that you are provided with, return the same instead of throwing error.""",
    middleware=[ToolCallLimitMiddleware(tool_name="webResearch", run_limit=3), log_agent_start,
                log_model_start, log_model_end, log_agent_end]
)


class ResearchAgent(BaseModel):
    query: str = Field(description="User Query")


@tool(args_schema=ResearchAgent)
def researchTopic_SubAgent(query: str):
    """Use this Subagent to do a research on the topic"""
    print("Line 23: Invoking SubAgent - research_SubAgent - ", query)

    prompt = researchTemplates["researchTopic"].invoke(
        {"topic_to_be_researched": query})

    result = researchAgent.invoke({"messages": [HumanMessage(prompt.text)]})
    # Only the text: a whole message would also send its reasoning and metadata.
    return result["messages"][-1].text or "The research returned no content."
