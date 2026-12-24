from src.maritime_agent.access import (
    verify_access_code,
    check_request,
)


def test_valid_access_code():
    assert verify_access_code("demo", "demo")


def test_invalid_access_code():
    assert not verify_access_code("wrong", "demo")


def test_missing_configuration():
    assert not verify_access_code("demo", None)


def test_empty_access_code():
    assert not verify_access_code("", "demo")


def test_first_request_allowed():
    assert check_request("Question", 0, None, 100)[0]


def test_session_limit():
    assert not check_request("Question", 5, None, 100)[0]


def test_cooldown_enforced():
    assert not check_request("Question", 1, 95, 100)[0]


def test_cooldown_completed():
    assert check_request("Question", 1, 85, 100)[0]


def test_prompt_length():
    assert not check_request("x" * 4001, 0, None, 100)[0]


def test_empty_prompt():
    assert not check_request("   ", 0, None, 100)[0]
