from dataclasses import dataclass
from typing import Any


ALLOWED_WORKFLOW_STATUSES = {
    "completed",
    "failed",
    "requires_approval",
    "blocked",
}

ALLOWED_EVIDENCE_SOURCES = {
    "invoice",
    "payment",
    "refund",
    "dispute",
    "dispute_history",
    "policy",
}


@dataclass(frozen=True)
class OutputGuardrailResult:
    allowed: bool
    reason: str
    category: str


def validate_agent_output(output: Any) -> OutputGuardrailResult:
    """
    Validate the structure and basic integrity of an agent response.

    This validation does not authorize financial operations or
    guarantee that an LLM-generated statement is factually correct.
    """

    if not isinstance(output, dict):
        return OutputGuardrailResult(
            False, "Agent output must be an object", "invalid_structure"
        )

    required_fields = {
        "final_response",
        "workflow_status",
        "evidence",
    }

    if not required_fields.issubset(output):
        return OutputGuardrailResult(
            False, "Agent output is missing required fields", "missing_fields"
        )

    final_response = output["final_response"]
    workflow_status = output["workflow_status"]
    evidence = output["evidence"]

    if not isinstance(final_response, str) or not final_response.strip():
        return OutputGuardrailResult(
            False, "Final response must be a non-empty string", "invalid_response"
        )

    if (
        not isinstance(workflow_status, str)
        or workflow_status not in ALLOWED_WORKFLOW_STATUSES
    ):
        return OutputGuardrailResult(
            False, "Unsupported workflow status", "invalid_status"
        )

    if not isinstance(evidence, list):
        return OutputGuardrailResult(
            False, "Evidence must be a list", "invalid_evidence"
        )

    for item in evidence:
        if not isinstance(item, dict):
            return OutputGuardrailResult(
                False, "Evidence item must be an object", "invalid_evidence"
            )

        required_evidence_fields = {
            "source",
            "source_id",
            "content",
        }

        if not required_evidence_fields.issubset(item):
            return OutputGuardrailResult(
                False, "Evidence item is missing required fields", "invalid_evidence"
            )

        if item["source"] not in ALLOWED_EVIDENCE_SOURCES:
            return OutputGuardrailResult(
                False, "Unknown evidence source", "invalid_evidence"
            )

        if not isinstance(item["source_id"], (int, str)) or isinstance(
            item["source_id"], bool
        ):
            return OutputGuardrailResult(
                False, "Evidence source ID is invalid", "invalid_evidence"
            )

        if not isinstance(item["content"], str) or not item["content"].strip():
            return OutputGuardrailResult(
                False, "Evidence content must be non-empty", "invalid_evidence"
            )

    return OutputGuardrailResult(
        True,
        "Agent output passed structural validation",
        "accepted",
    )
