"""
Input validation utilities.

Validates common data formats used in dental insurance verification.
"""

import re
from datetime import date


def validate_cdt_code(code: str) -> bool:
    """
    Validate a CDT (Current Dental Terminology) code.

    CDT codes follow the pattern D#### where # is a digit.

    Args:
        code: CDT code to validate.

    Returns:
        True if valid CDT code format.
    """
    if not code:
        return False

    pattern = r"^D\d{4}$"
    return bool(re.match(pattern, code.upper()))


def validate_subscriber_id(subscriber_id: str) -> bool:
    """
    Validate a subscriber/member ID.

    Most subscriber IDs are alphanumeric, 5-20 characters.
    Some payers use specific formats, but this is a general validation.

    Args:
        subscriber_id: Subscriber ID to validate.

    Returns:
        True if valid subscriber ID format.
    """
    if not subscriber_id:
        return False

    # Remove common formatting characters
    cleaned = re.sub(r"[-\s]", "", subscriber_id)

    # Must be alphanumeric, 5-20 characters
    if not re.match(r"^[A-Za-z0-9]{5,20}$", cleaned):
        return False

    return True


def validate_group_number(group_number: str | None) -> bool:
    """
    Validate a group number.

    Group numbers are typically alphanumeric, 3-15 characters.

    Args:
        group_number: Group number to validate.

    Returns:
        True if valid or None (group numbers are optional).
    """
    if group_number is None:
        return True

    # Remove common formatting
    cleaned = re.sub(r"[-\s]", "", group_number)

    # Allow alphanumeric, 3-15 characters
    return bool(re.match(r"^[A-Za-z0-9]{3,15}$", cleaned))


def validate_npi(npi: str) -> bool:
    """
    Validate a National Provider Identifier (NPI).

    NPI is a 10-digit number with a check digit.

    Args:
        npi: NPI to validate.

    Returns:
        True if valid NPI.
    """
    if not npi:
        return False

    # Must be exactly 10 digits
    if not re.match(r"^\d{10}$", npi):
        return False

    # Luhn algorithm validation (NPI uses a variant)
    # The prefix "80840" is prepended for the check
    prefixed = "80840" + npi

    total = 0
    for i, digit in enumerate(reversed(prefixed)):
        d = int(digit)
        if i % 2 == 0:
            d *= 2
            if d > 9:
                d -= 9
        total += d

    return total % 10 == 0


def validate_date_of_birth(dob: date) -> tuple[bool, str | None]:
    """
    Validate a date of birth.

    Args:
        dob: Date of birth to validate.

    Returns:
        Tuple of (is_valid, error_message).
    """
    today = date.today()

    if dob > today:
        return False, "Date of birth cannot be in the future"

    age = (
        today.year
        - dob.year
        - ((today.month, today.day) < (dob.month, dob.day))
    )

    if age > 120:
        return False, "Date of birth suggests age over 120 years"

    if age < 0:
        return False, "Invalid date of birth"

    return True, None


def validate_ssn_last_four(ssn_last_four: str | None) -> bool:
    """
    Validate last 4 digits of SSN.

    Args:
        ssn_last_four: Last 4 digits of SSN.

    Returns:
        True if valid or None.
    """
    if ssn_last_four is None:
        return True

    return bool(re.match(r"^\d{4}$", ssn_last_four))


def validate_email(email: str) -> bool:
    """
    Validate an email address.

    Args:
        email: Email address to validate.

    Returns:
        True if valid email format.
    """
    if not email:
        return False

    # Basic email pattern
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def sanitize_name(name: str) -> str:
    """
    Sanitize a name for safe storage and display.

    Removes potentially dangerous characters while preserving
    legitimate name characters (accents, hyphens, apostrophes).

    Args:
        name: Name to sanitize.

    Returns:
        Sanitized name.
    """
    if not name:
        return ""

    # Remove control characters and most special characters
    # Allow letters (including accented), spaces, hyphens, apostrophes, periods
    sanitized = re.sub(r"[^\w\s\-'.\u00C0-\u024F]", "", name)

    # Collapse multiple spaces
    sanitized = re.sub(r"\s+", " ", sanitized)

    return sanitized.strip()
