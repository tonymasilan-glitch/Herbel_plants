"""Server-side input sanitization and validation rules."""

import re
from typing import Dict, Optional, Tuple

from config import (
    MAX_EMAIL_LENGTH,
    MAX_MESSAGE_LENGTH,
    MAX_NAME_LENGTH,
    MAX_SEARCH_QUERY_LENGTH,
    MAX_SUBJECT_LENGTH,
    MIN_MESSAGE_LENGTH,
)

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def parse_positive_int(raw_value: str) -> Optional[int]:
    """Parse a strictly positive integer ID from a URL segment."""
    if not raw_value or not raw_value.isdigit():
        return None
    value = int(raw_value)
    return value if value > 0 else None


def normalize_search_query(raw_query: str) -> Tuple[str, Optional[str]]:
    """Trim whitespace, collapse internal spaces, and validate search length."""
    if raw_query is None:
        return "", None
    cleaned = " ".join(raw_query.strip().split())
    if len(cleaned) > MAX_SEARCH_QUERY_LENGTH:
        return "", f"Search query must not exceed {MAX_SEARCH_QUERY_LENGTH} characters."
    return cleaned, None


def validate_feedback_payload(data: dict) -> Tuple[Optional[Dict[str, str]], Dict[str, str]]:
    """Validate contact/feedback fields and return (cleaned_data, errors)."""
    errors: Dict[str, str] = {}

    user_name = str(data.get("user_name", "")).strip()
    email = str(data.get("email", "")).strip()
    subject = str(data.get("subject", "")).strip()
    message = str(data.get("message", "")).strip()

    if not user_name:
        errors["user_name"] = "Full name is required."
    elif len(user_name) < 2:
        errors["user_name"] = "Full name must be at least 2 characters."
    elif len(user_name) > MAX_NAME_LENGTH:
        errors["user_name"] = f"Full name must not exceed {MAX_NAME_LENGTH} characters."

    if not email:
        errors["email"] = "Email address is required."
    elif len(email) > MAX_EMAIL_LENGTH or not EMAIL_REGEX.match(email):
        errors["email"] = "Please enter a valid email address."

    if not subject:
        errors["subject"] = "Subject is required."
    elif len(subject) < 3:
        errors["subject"] = "Subject must be at least 3 characters."
    elif len(subject) > MAX_SUBJECT_LENGTH:
        errors["subject"] = f"Subject must not exceed {MAX_SUBJECT_LENGTH} characters."

    if not message:
        errors["message"] = "Message is required."
    elif len(message) < MIN_MESSAGE_LENGTH:
        errors["message"] = f"Message must be at least {MIN_MESSAGE_LENGTH} characters."
    elif len(message) > MAX_MESSAGE_LENGTH:
        errors["message"] = f"Message must not exceed {MAX_MESSAGE_LENGTH} characters."

    if errors:
        return None, errors

    return (
        {
            "user_name": user_name,
            "email": email,
            "subject": subject,
            "message": message,
        },
        {},
    )
