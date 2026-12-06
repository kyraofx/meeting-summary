import pytest

from metrics import (
    estimate_tokens,
    calculate_cost,
    check_request,
    calculate_effective_tps,
    calculate_performance
)


def test_token_estimation():

    assert estimate_tokens("12345678") == 2


def test_empty_token_estimation():

    assert estimate_tokens("") == 0


def test_cost_calculation():

    cost = calculate_cost(1000, 500)

    assert cost == pytest.approx(0.00024)


def test_valid_context():

    result = check_request(
        instructions="Summarize this meeting.",
        transcript="The team approved the project.",
        schema={},
        max_output=1200
    )

    assert result["fits"] is True
    assert result["within_budget"] is True


def test_oversized_context():

    result = check_request(
        instructions="Summarize this meeting.",
        transcript="a" * 200000,
        schema={},
        max_output=1200
    )

    assert result["fits"] is False


def test_invalid_output_budget():

    result = check_request(
        instructions="Summarize this meeting.",
        transcript="Test transcript.",
        schema={},
        max_output=40000
    )

    assert result["fits"] is False


def test_spending_limit():

    result = check_request(
        instructions="Summarize this meeting.",
        transcript="a" * 1000000,
        schema={},
        max_output=3500
    )

    assert result["within_budget"] is False


def test_effective_tps():

    assert calculate_effective_tps(500, 10) == 50


def test_zero_latency():

    assert calculate_effective_tps(500, 0) is None


def test_missing_token_usage():

    assert calculate_effective_tps(None, 10) is None


def test_empty_performance():

    result = calculate_performance([])

    assert result["total_submissions"] == 0
    assert result["success_rate"] is None


def test_session_performance():

    results = [
        {
            "api_attempted": True,
            "success": True,
            "latency": 10,
            "total_tokens": 1000,
            "actual_cost_estimate": 0.001
        },
        {
            "api_attempted": True,
            "success": False
        },
        {
            "api_attempted": False,
            "success": False
        }
    ]

    performance = calculate_performance(results)

    assert performance["successful"] == 1
    assert performance["failed"] == 1
    assert performance["rejected"] == 1
    assert performance["success_rate"] == 50