from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import AIMessage, HumanMessage, SystemMessage
from datetime import date
from dotenv import load_dotenv
from subAgents.researchAgent import research_SubAgent
from langchain.chat_models import init_chat_model

load_dotenv()

MasterAgentSystemPrompt = f"""
You are the research agent helping the users to research, analyze and return the final Report to the users.
- Incase of ambiguity, ask the user
- Utilize the suitable tools to research, analyze and build a proper report. 
- today's date is {date.today()}
"""

model = init_chat_model(model="groq:openai/gpt-oss-20b",
                        max_retries=3, max_tokens=1000)
agent = create_agent(
    model=model,
    tools=[research_SubAgent],
    system_prompt=MasterAgentSystemPrompt
)

runs = 0
max_runs = 10

while True and runs < max_runs:
    i = input("User: ")
    if i.lower() == "exit" or i.lower() == "quit":
        break
    result = agent.invoke({"messages": [{"role": "user", "content": i}]})
    print("Research Result - Line 30: ", result, '\n', type(result))
    runs += 1
