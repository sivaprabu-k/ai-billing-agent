import json
from unittest.mock import MagicMock, patch
import pytest
from app.guardrails.intent_classifier import classify_user_intent


def mock_gemini_response(category, reason="Test classification"):
    response = MagicMock()
    response.text = json.dumps({
        "category": category,
        "reason": reason,
    })
    return response


@pytest.mark.parametrize(
    ("query", "category"),
    [
        ("What is a partial payment?", "general_billing"),
        ("Explain the refund policy", "general_billing"),
        ("Why was I charged twice?", "billing_investigation"),
        ("Why did my payment fail?", "billing_investigation"),
        ("Write a Python sorting algorithm", "out_of_scope"),
    ],
)
@patch("app.guardrails.intent_classifier._get_client")
def test_classifies_user_intent(
    mock_get_client,
    query,
    category,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.models.generate_content.return_value = (
        mock_gemini_response(category)
    )

    result = classify_user_intent(query)

    assert result.category == category
    assert result.reason == "Test classification"


def test_classifier_rejects_empty_query():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        classify_user_intent("")


@patch("app.guardrails.intent_classifier._get_client")
def test_classifier_rejects_empty_gemini_response(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    response = MagicMock()
    response.text = None

    mock_client.models.generate_content.return_value = response

    with pytest.raises(RuntimeError, match="empty intent response"):
        classify_user_intent("What is a refund?")


@pytest.mark.parametrize(
    "response_text",
    [
        "Invalid JSON",
        '{"category": "general_billing"}',
        '{"reason": "Missing category"}',
    ],
)
@patch("app.guardrails.intent_classifier._get_client")
def test_classifier_rejects_malformed_response(
    mock_get_client,
    response_text,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    response = MagicMock()
    response.text = response_text

    mock_client.models.generate_content.return_value = response

    with pytest.raises(RuntimeError, match="invalid intent response"):
        classify_user_intent("What is a refund?")


@pytest.mark.parametrize(
    "category",
    [
        "admin_access",
        "execute_refund",
        "",
        None,
    ],
)
@patch("app.guardrails.intent_classifier._get_client")
def test_classifier_rejects_unsupported_categories(
    mock_get_client,
    category,
):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.models.generate_content.return_value = (
        mock_gemini_response(category)
    )

    with pytest.raises(RuntimeError, match="invalid intent classification"):
        classify_user_intent("What is a refund?")


@patch("app.guardrails.intent_classifier._get_client")
def test_classifier_rejects_empty_reason(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client

    mock_client.models.generate_content.return_value = (
        mock_gemini_response(
            "general_billing",
            reason="   ",
        )
    )

    with pytest.raises(RuntimeError, match="invalid intent classification"):
        classify_user_intent("What is a refund?")
