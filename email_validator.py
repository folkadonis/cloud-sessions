"""Simple email address validation."""

import re
from typing import Optional


_EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def validate_email(email: Optional[str]) -> bool:
    """Return whether email has a basic valid local-part and domain format."""
    return isinstance(email, str) and _EMAIL_PATTERN.fullmatch(email) is not None
