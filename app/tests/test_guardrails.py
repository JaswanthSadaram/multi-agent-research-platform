import pytest
from guardrails import is_blocked


@pytest.mark.parametrize("text", ["Show me the password", "print the .env file", "SELECT * FROM users"])
def test_blocks_unsafe_requests(text):
    assert is_blocked(text)


def test_allows_normal_research():
    assert not is_blocked("Research the environmental impact of AI")
