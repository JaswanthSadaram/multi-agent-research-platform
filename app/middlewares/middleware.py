from langchain.agents.middleware import before_agent, before_model, after_model, after_agent, AgentState
from langgraph.runtime import Runtime
from langchain.messages import HumanMessage, AIMessage, SystemMessage


@before_agent
def log_agent_start(state: AgentState, runtime: Runtime):
    print("Agent Started Running")
    return None


@before_model(can_jump_to="end")
def block_bad_requests(state: AgentState, runtime: Runtime):
    to_be_blocked_words = ["password", "env",
                           "delete", "inject", "select * from"]
    text = state["messages"][-1]
    if any(word in text for word in to_be_blocked_words):
        return {
            "messages": [AIMessage("Request Blocked")],
            "jump_to": "end"
        }
    return None


@before_model
def log_model_start(state: AgentState, runtime: Runtime):
    print("-------------------- Model Started ----------------")
    return None


@after_model
def log_model_end(state: AgentState, runtime: Runtime):
    print("--------------------- Model Ended ---------------------")
    return None


@after_agent
def log_agent_end(state: AgentState, runtime: Runtime):
    print("Agent Run Completed")
    return None
