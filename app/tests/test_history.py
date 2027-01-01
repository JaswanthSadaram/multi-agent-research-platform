from langchain.messages import AIMessage, HumanMessage, ToolMessage
from middlewares.middleware import MAX_OLD_CHARS, MAX_OLD_MESSAGES, shorten_messages


def turn(n):
    call = {"name": "research", "args": {"query": "q"}, "id": str(n)}
    return [HumanMessage(f"question {n}"), AIMessage("", tool_calls=[call]),
            ToolMessage("x" * 9000, tool_call_id=str(n))]


def test_current_question_is_kept_in_full():
    assert shorten_messages(turn(1)) == turn(1)


def test_old_questions_are_shortened():
    messages = []
    for n in range(5):
        messages += turn(n) + [AIMessage("a" * 9000)]
    current = turn(5)
    result = shorten_messages(messages + current)

    old = result[:-len(current)]
    assert result[-len(current):] == current
    assert [m.type for m in old] == ["human", "ai"] * (MAX_OLD_MESSAGES // 2)
    assert old[0].text == "question 3"
    assert all(len(m.text) <= MAX_OLD_CHARS for m in old)
