"""PII handling, applied to everything that goes in or out of the model.

lookup_order returns card numbers and emails, so tool results are cleaned too.
"""

from langchain.agents.middleware import PIIMiddleware

pii = [
    PIIMiddleware(
        "credit_card",
        strategy="mask",
        apply_to_input=True,
        apply_to_output=True,
        apply_to_tool_results=True,
    ),
    PIIMiddleware(
        "email",
        strategy="redact",
        apply_to_input=True,
        apply_to_output=True,
        apply_to_tool_results=True,
    ),
]
