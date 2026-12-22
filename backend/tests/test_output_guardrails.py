
import pytest

from app.guardrails.output_guardrails import validate_agent_output


def test_accepts_valid_agent_output():
    output = {
        "final_response": "Your invoice payment is successful.",
        "workflow_status": "completed",
        "evidence": [
            {
                "source": "invoice",
                "source_id": 101,
                "content": "Invoice INV-2026-001 is marked as paid.",
            }
        ],
    }

    result = validate_agent_output(output)

    assert result.allowed is True
    assert result.category == "accepted"


@pytest.mark.parametrize(
    "output, expected_category",
    [
        (None, "invalid_structure"),
        ("invalid output", "invalid_structure"),
        ([], "invalid_structure"),
        ({}, "missing_fields"),
        (
            {
                "final_response": "",
                "workflow_status": "completed",
                "evidence": [],
            },
            "invalid_response",
        ),
        (
            {
                "final_response": "Payment verified.",
                "workflow_status": "unknown",
                "evidence": [],
            },
            "invalid_status",
        ),
        (
            {
                "final_response": "Payment verified.",
                "workflow_status": "completed",
                "evidence": "invalid",
            },
            "invalid_evidence",
        ),
    ],
)
def test_rejects_invalid_agent_output(output, expected_category):
    result = validate_agent_output(output)

    assert result.allowed is False
    assert result.category == expected_category



@pytest.mark.parametrize(
    "evidence, expected_category",
    [
        ("invalid", "invalid_evidence"),
        ({}, "invalid_evidence"),
        (
            {
                "source": "unknown",
                "source_id": 1,
                "content": "Some evidence",
            },
            "invalid_evidence",
        ),
        (
            {
                "source": "invoice",
                "source_id": True,
                "content": "Some evidence",
            },
            "invalid_evidence",
        ),
        (
            {
                "source": "invoice",
                "source_id": 1,
                "content": "",
            },
            "invalid_evidence",
        ),
    ],
)
def test_rejects_invalid_evidence(evidence, expected_category):
    output = {
        "final_response": "Payment verified.",
        "workflow_status": "completed",
        "evidence": [evidence],
    }

    result = validate_agent_output(output)

    assert result.allowed is False
    assert result.category == expected_category
