import json

from unittest.mock import MagicMock

from analyzer import analyze_meeting


def test_empty_title():

    client = MagicMock()

    result = analyze_meeting(
        client=client,
        title="",
        transcript="Test meeting."
    )

    assert result["success"] is False
    assert result["api_attempted"] is False

    client.chat.completions.create.assert_not_called()


def test_empty_transcript():

    client = MagicMock()

    result = analyze_meeting(
        client=client,
        title="Test Meeting",
        transcript=""
    )

    assert result["success"] is False

    client.chat.completions.create.assert_not_called()


def test_invalid_audience():

    client = MagicMock()

    result = analyze_meeting(
        client=client,
        title="Test Meeting",
        transcript="Test transcript.",
        audience="invalid"
    )

    assert result["success"] is False


def test_oversized_transcript():

    client = MagicMock()

    result = analyze_meeting(
        client=client,
        title="Test Meeting",
        transcript="a" * 200000
    )

    assert result["success"] is False
    assert result["api_attempted"] is False

    client.chat.completions.create.assert_not_called()


def create_mock_client(content):

    client = MagicMock()

    response = MagicMock()

    response.id = "test-response"
    response.model = "test-model"

    response.usage.prompt_tokens = 500
    response.usage.completion_tokens = 200
    response.usage.total_tokens = 700

    choice = MagicMock()

    choice.finish_reason = "stop"
    choice.message.content = content

    response.choices = [choice]

    client.chat.completions.create.return_value = response

    return client


def test_successful_analysis():

    content = json.dumps({
        "participants": [
            {"name": "Alex", "role": "Engineer"}
        ],
        "executive_summary": "The project was approved.",
        "discussion_points": [],
        "decisions": ["Approve project"],
        "action_items": [],
        "unresolved_issues": [],
        "risks": [],
        "next_meeting": None
    })

    client = create_mock_client(content)

    result = analyze_meeting(
        client=client,
        title="Test Meeting",
        transcript="Alex: The project is approved."
    )

    assert result["success"] is True
    assert result["record"].metadata.total_tokens == 700
    assert result["record"].metadata.validation == "passed"

    client.chat.completions.create.assert_called_once()


def test_invalid_json_response():

    client = create_mock_client("Invalid JSON")

    result = analyze_meeting(
        client=client,
        title="Test Meeting",
        transcript="Test transcript."
    )

    assert result["success"] is False
    assert result["api_attempted"] is True


def test_empty_response():

    client = create_mock_client("")

    result = analyze_meeting(
        client=client,
        title="Test Meeting",
        transcript="Test transcript."
    )

    assert result["success"] is False


def test_incomplete_response():

    client = create_mock_client("{}")

    response = client.chat.completions.create.return_value

    response.choices[0].finish_reason = "length"

    result = analyze_meeting(
        client=client,
        title="Test Meeting",
        transcript="Test transcript."
    )

    assert result["success"] is False


def test_api_connection_failure():

    import httpx

    from openai import APIConnectionError

    client = MagicMock()

    client.chat.completions.create.side_effect = (
        APIConnectionError(
            request=httpx.Request(
                "POST",
                "https://example.com"
            )
        )
    )

    result = analyze_meeting(
        client=client,
        title="Test Meeting",
        transcript="Test transcript."
    )

    assert result["success"] is False
    assert result["api_attempted"] is True