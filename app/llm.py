from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import AIMessage, HumanMessage, SystemMessage
from datetime import date
from dotenv import load_dotenv
from subAgents.research_SubAgent import researchTopic_SubAgent
from subAgents.analyze_SubAgent import analyzeReports_SubAgent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from middlewares.middleware import log_agent_start, log_model_start, log_model_end, log_agent_end, block_bad_requests, shorten_history

load_dotenv()


def build_agent(checkpointer=None):
    """Used by both the command line (below) and the web API (api.py)."""
    MasterAgentSystemPrompt = f"""
    You are the research agent helping the users to research, analyze and return the final Report to the users.
    - Incase of ambiguity, state your assumption and continue.
    - Utilize the suitable tools to research, analyze and build a proper report. 
    - Keep the final report under 700 words.
    - today's date is {date.today()}
    """

    # Groq's free tier allows 8000 tokens per minute, and max_tokens counts towards it.
    model = init_chat_model(model="groq:openai/gpt-oss-120b",
                            max_retries=3, max_tokens=2500)
    return create_agent(
        model=model,
        tools=[researchTopic_SubAgent, analyzeReports_SubAgent],
        system_prompt=MasterAgentSystemPrompt,
        checkpointer=checkpointer,
        middleware=[log_agent_start, block_bad_requests,
                    shorten_history,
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
