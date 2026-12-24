"""Lightweight access safeguards for the AI demonstration."""

import hmac
import math

MAX_REQUESTS = 5
COOLDOWN_SECONDS = 15
MAX_PROMPT_LENGTH = 4000


def verify_access_code(provided, expected):
    if not expected or not provided:
        return False

    return hmac.compare_digest(
        provided.encode("utf-8"),
        expected.encode("utf-8"),
    )


def check_request(
    question,
    request_count,
    last_request,
    now,
):
    if not question.strip():
        return False, "Enter a maritime business question."

    if len(question) > MAX_PROMPT_LENGTH:
        return False, "Question exceeds the maximum length."

    if request_count >= MAX_REQUESTS:
        return False, "Session AI request limit reached."

    if last_request is not None:
        remaining = COOLDOWN_SECONDS - (now - last_request)

        if remaining > 0:
            return False, (
                f"Wait {math.ceil(remaining)} seconds "
                "before submitting another AI request."
            )

    return True, ""
