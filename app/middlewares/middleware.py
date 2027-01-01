from langchain.agents.middleware import before_agent, before_model, after_model, after_agent, wrap_model_call, AgentState
from langgraph.runtime import Runtime
from langchain.messages import HumanMessage, AIMessage, SystemMessage
from guardrails import is_blocked

MAX_OLD_MESSAGES = 4  # the last 2 questions and answers
MAX_OLD_CHARS = 1500  # per old message, about 400 tokens


def shorten_messages(messages):
    """Keep the current question and its tool results in full, and shorten older ones."""
    start = max((i for i, m in enumerate(messages)
                 if isinstance(m, HumanMessage)), default=0)
    old = [m for m in messages[:start]
           if isinstance(m, HumanMessage)
           or (isinstance(m, AIMessage) and not m.tool_calls)]
    return [type(m)(m.text[:MAX_OLD_CHARS]) for m in old[-MAX_OLD_MESSAGES:]] + messages[start:]


@wrap_model_call
def shorten_history(request, handler):
    """Stops follow-up questions from going over Groq's token limit."""
    return handler(request.override(messages=shorten_messages(request.messages)))


@before_agent
def log_agent_start(state: AgentState, runtime: Runtime):
    print("Agent Started Running")
    return None


@before_agent(can_jump_to="end")
def block_bad_requests(state: AgentState, runtime: Runtime):
    if is_blocked(state["messages"][-1].text):
        return {"messages": [AIMessage("Request Blocked")], "jump_to": "end"}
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
