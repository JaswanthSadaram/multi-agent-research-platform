from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from pydantic import BaseModel, Field
from tools.researchAgentTools import webResearch
from dotenv import load_dotenv
from promptTemplates.promptTemplates import researchTemplates
from langchain.chat_models import init_chat_model
load_dotenv()

model = init_chat_model(model="groq:openai/gpt-oss-20b",
                        max_retries=3, max_tokens=1000)
researchAgent = create_agent(
    model=model,
    tools=[webResearch],
    system_prompt="You are a research agent. You need to use the available tools and research about the requested topic. Incase of ambiguit, ask the user for clarification. incase if you are not able to utilize any tools that you are provided with, return the same instead of throwing error."
)


class ResearchAgent(BaseModel):
    topicName: str = Field(description="Topic to research")


@tool(args_schema=ResearchAgent)
def research_SubAgent(topicName: str):
    """Research Subagent. Use this Subagent to do a research on the topic"""
    print("Line 23: Invoking SubAgent - research_SubAgent - ", topicName)

    prompt = researchTemplates["researchTopic"].invoke(
        {"topic_to_be_researched": topicName})

    result = researchAgent.invoke({"messages": [HumanMessage(prompt.text)]})
    print(result["messages"][-1])
    return result
