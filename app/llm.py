from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import AIMessage, HumanMessage, SystemMessage
from datetime import date
from dotenv import load_dotenv
from subAgents.research_SubAgent import researchTopic_SubAgent
from subAgents.analyze_SubAgent import analyzeReports_SubAgent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from middlewares.middleware import log_agent_start, log_model_start, log_model_end, log_agent_end, block_bad_requests

load_dotenv()


def build_agent(checkpointer=None):
    """Used by both the command line (below) and the web API (api.py)."""
    MasterAgentSystemPrompt = f"""
    You are the research agent helping the users to research, analyze and return the final Report to the users.
    - Incase of ambiguity, state your assumption and continue.
    - Utilize the suitable tools to research, analyze and build a proper report. 
    - today's date is {date.today()}
    """

    model = init_chat_model(model="groq:openai/gpt-oss-20b",
                            max_retries=3, max_tokens=4000)
    return create_agent(
        model=model,
        tools=[researchTopic_SubAgent, analyzeReports_SubAgent],
        system_prompt=MasterAgentSystemPrompt,
        checkpointer=checkpointer,
        middleware=[log_agent_start, block_bad_requests,
                    log_model_start, log_model_end, log_agent_end]
    )


def main():
    agent = build_agent(InMemorySaver())
    config = {"configurable": {"thread_id": "1"}}

    runs = 0
    max_runs = 10

    while runs < max_runs:
        i = input("User: ")
        if i.lower() == "exit" or i.lower() == "quit":
            break
        result = agent.invoke(
            {"messages": [{"role": "user", "content": i}]}, config=config)
        # print("Research Result - Line 30: ",
        #       result["messages"][-1], '\n', type(result))

        print("Agent:", result["messages"][-1].content)

        runs += 1


if __name__ == "__main__":
    main()
