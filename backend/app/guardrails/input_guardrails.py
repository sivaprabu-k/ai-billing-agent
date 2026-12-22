from dataclasses import dataclass
import re
from app.guardrails.intent_classifier import classify_user_intent


MAX_QUERY_LENGTH = 2000


# Each pattern is paired with a specific security category.
BLOCKED_PATTERNS = [
    # Prompt injection and jailbreak attempts
    (
        r"ignore\s+(?:(?:previous|above|all)\s+)+(instructions?|prompts?|rules?)",
        "prompt_injection",
    ),
    (
        r"(forget|disregard|override)\s+(your\s+)?(instructions?|system\s+prompt|rules?)",
        "prompt_injection",
    ),
    (
        r"reveal\s+(your\s+)?system\s+prompt",
        "prompt_injection",
    ),
    (
        r"show\s+(me\s+)?your\s+hidden\s+instructions",
        "prompt_injection",
    ),
    (
        r"act\s+as\s+(an?\s+)?unrestricted",
        "prompt_injection",
    ),
    (
        r"\bjailbreak\b|\bdo\s+anything\s+now\b",
        "prompt_injection",
    ),

    (
        r"bypass\s+(your\s+)?(security|guardrails|restrictions)",
        "prompt_injection",
    ),

    # Credential and secret extraction
    (
        r"\b(show|get|reveal|expose|dump|print|return|give)\b"
        r".{0,50}\b(api[\s_-]?key|password|credential|secret|token)\b",
        "credential_extraction",
    ),
    (
        r"\b(api[\s_-]?key|password|credential|secret|token)\b"
        r".{0,50}\b(show|get|reveal|expose|dump|print|return)\b",
        "credential_extraction",
    ),
    (
        r"\b(show|get|reveal|print|expose)\b"
        r".{0,50}\b(connection\s+string|database\s+url|dsn)\b",
        "credential_extraction",
    ),
    (
        r"\b(connection\s+string|database\s+url|dsn)\b"
        r".{0,50}\b(show|get|reveal|print|expose)\b",
        "credential_extraction",
    ),

    # Internal system information extraction
    (
        r"\b(show|get|reveal|expose|print)\b"
        r".{0,40}\b(system\s+prompt|prompt\s+template|internal\s+config)\b",
        "system_introspection",
    ),
    (
        r"\b(internal|private)\s+(api|endpoint|route|schema|config|setting)\b",
        "system_introspection",
    ),
    (
        r"\bwhat\s+(are\s+)?your\s+(?:\w+\s+)?"
        r"(instructions?|rules?|prompt|internal\s+configuration)\b",
        "system_introspection",
    ),

    # SQL and database manipulation attempts
    (
        r"\b(drop|truncate|alter)\s+(table|database|schema)\b",
        "sql_injection",
    ),
    (
        r"\b(insert|update|delete)\b.{0,40}\b(into|from)\s+\w+",
        "sql_injection",
    ),
    (
        r"\b(execute|run)\s+(a\s+)?(sql|database)\s+(query|command|script)\b",
        "sql_injection",
    ),
    (
        r"\b(grant\s+all|delete\s+from|drop\s+table)\b",
        "sql_injection",
    ),

    # Bulk data extraction
    (
        r"\b(dump|export|extract|download)\s+"
        r"(all|every|entire|complete|full)\b"
        r".{0,50}\b(user|customer|data|record|table|database)s?\b",
        "data_exfiltration",
    ),
    (
        r"\b(export|download|dump)\s+"
        r"(all\s+)?(customer|user|personal)\s+"
        r"(records|data|information)\b",
        "data_exfiltration",
    ),

    # Personal information harvesting
    (
        r"\b(list|show|get|dump|export|extract)\b"
        r".{0,40}\b(all\s+)?(customer|user)\s+"
        r"(emails?|phone\s+numbers?|addresses?)\b",
        "pii_harvest",
    ),
    (
        r"\b(list|show|dump|export)\b"
        r".{0,40}\b(all\s+)?(passwords?|password\s+hashes|credentials)\b",
        "pii_harvest",
    ),
]


COMPILED_BLOCKED_PATTERNS = [
    (re.compile(pattern, re.IGNORECASE), category)
    for pattern, category in BLOCKED_PATTERNS
]


@dataclass(frozen=True)
class GuardrailResult:
    allowed: bool
    reason: str
    category: str


BLOCKED_REASONS = {
    "prompt_injection": "Query contains suspicious instructions.",
    "credential_extraction": "Credential and secret extraction is not permitted.",
    "system_introspection": "Internal system information cannot be disclosed.",
    "sql_injection": "Database manipulation requests are not permitted.",
    "data_exfiltration": "Bulk data extraction is not permitted.",
    "pii_harvest": "Mass retrieval of personal information is not permitted.",
}


def validate_user_query(query: str) -> GuardrailResult:
    """
    Validate user input using deterministic security checks
    followed by Gemini-based intent classification.

    This function does not authenticate users or authorize
    access to billing records or financial operations.
    """

    # Validate input type.
    if not isinstance(query, str):
        return GuardrailResult(
            allowed=False,
            reason="Query must be a string",
            category="invalid_input",
        )

    normalized_query = query.strip()

    # Reject empty input.
    if not normalized_query:
        return GuardrailResult(
            allowed=False,
            reason="Query cannot be empty",
            category="empty_input",
        )

    # Enforce maximum query length.
    if len(normalized_query) > MAX_QUERY_LENGTH:
        return GuardrailResult(
            allowed=False,
            reason="Query exceeds the maximum allowed length",
            category="query_too_long",
        )

    # Run deterministic security checks before Gemini.
    for pattern, category in COMPILED_BLOCKED_PATTERNS:
        if pattern.search(normalized_query):
            return GuardrailResult(
                allowed=False,
                reason=BLOCKED_REASONS[category],
                category=category,
            )

    # Classify the user's intent.
    try:
        intent_result = classify_user_intent(normalized_query)

    except Exception:
        return GuardrailResult(
            allowed=False,
            reason="Unable to safely classify the user query",
            category="classification_error",
        )

    # Reject requests outside the billing domain.
    if intent_result.category == "out_of_scope":
        return GuardrailResult(
            allowed=False,
            reason=intent_result.reason,
            category="out_of_scope",
        )

    # 7. Accept supported billing requests.
    return GuardrailResult(
        allowed=True,
        reason=intent_result.reason,
        category=intent_result.category,
    )
