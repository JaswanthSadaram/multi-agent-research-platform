from langchain.tools import tool
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from promptTemplates.promptTemplates import analyzeTemplates
from middlewares.middleware import log_agent_start, log_model_start, log_model_end, log_agent_end, block_bad_requests

model = init_chat_model(model="groq:openai/gpt-oss-120b",
                        temperature=0,
                        max_retries=3,
                        max_tokens=1500,
                        reasoning_effort="low")
agent = create_agent(
    model=model,
    tools=[],
    system_prompt="You are an angent and your task is to Analyze the Researched Content and provide the brief, easy to understand points to the end user, in under 300 words.",
    middleware=[log_agent_start,
                log_model_start, log_model_end, log_agent_end]
)


class AnalyzeReport(BaseModel):
    topicOneResearchContent: str = Field(
        description="Researched Content of topic One")


@tool(args_schema=AnalyzeReport)
def analyzeReports_SubAgent(topicOneResearchContent: str):
    """This tool is used to analyze the Researched Content and Provide a brief output to the enduser"""
    prompt = analyzeTemplates["analyzeTheTopic"].invoke({
        "researched_content": topicOneResearchContent
    }).text
    result = agent.invoke({"messages": [HumanMessage(prompt)]})
    # Only the text: a whole message would also send its reasoning and metadata.
    return result["messages"][-1].text
