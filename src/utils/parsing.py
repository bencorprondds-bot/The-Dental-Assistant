"""
Parsing utilities for extracting data from various formats.

Used by both EDI parser and scrapers.
"""

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Optional


def parse_currency(value: str | None) -> Optional[Decimal]:
    """
    Parse a currency string into a Decimal.

    Handles various formats:
    - "$1,234.56"
    - "1234.56"
    - "$1,234"
    - "1,234.56 USD"

    Args:
        value: Currency string to parse.

    Returns:
        Decimal amount or None if parsing fails.
    """
    if not value:
        return None

    # Remove currency symbols, commas, and whitespace
    cleaned = re.sub(r"[^\d.]", "", value.strip())

    if not cleaned:
        return None

    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return None


def parse_percentage(value: str | None) -> Optional[int]:
    """
    Parse a percentage string into an integer.

    Handles various formats:
    - "80%"
    - "80"
    - "80 percent"
    - "0.80" (converts to 80)

    Args:
        value: Percentage string to parse.

    Returns:
        Integer percentage (0-100) or None if parsing fails.
    """
    if not value:
        return None

    # Extract numeric portion
    match = re.search(r"(\d+(?:\.\d+)?)", value.strip())
    if not match:
        return None

    try:
        num = float(match.group(1))

        # If value is between 0 and 1, assume it's a decimal percentage
        if 0 < num < 1:
            num = num * 100

        return int(round(num))
    except (ValueError, TypeError):
        return None


def parse_date(value: str | None, formats: list[str] | None = None) -> Optional[date]:
    """
    Parse a date string into a date object.

    Args:
        value: Date string to parse.
        formats: List of format strings to try. Defaults to common US formats.

    Returns:
        date object or None if parsing fails.
    """
    if not value:
        return None

    if formats is None:
        formats = [
            "%m/%d/%Y",      # 01/15/2024
            "%m-%d-%Y",      # 01-15-2024
            "%Y-%m-%d",      # 2024-01-15 (ISO)
            "%m/%d/%y",      # 01/15/24
            "%B %d, %Y",     # January 15, 2024
            "%b %d, %Y",     # Jan 15, 2024
            "%d %B %Y",      # 15 January 2024
            "%Y%m%d",        # 20240115 (EDI format)
        ]

    cleaned = value.strip()

    for fmt in formats:
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue

    return None


def parse_frequency_months(frequency_text: str) -> Optional[int]:
    """
    Parse a frequency limitation text into months.

    Examples:
    - "2 per calendar year" -> 12
    - "1 per 6 months" -> 6
    - "1 per 60 months" -> 60
    - "once every 3 years" -> 36
    - "1 per lifetime" -> None (special case)

    Args:
        frequency_text: Frequency limitation text.

    Returns:
        Number of months in the frequency period, or None for lifetime.
    """
    text = frequency_text.lower().strip()

    # Check for lifetime
    if "lifetime" in text:
        return None  # Special case

    # Extract number and unit
    patterns = [
        # "1 per 6 months", "2 every 12 months"
        (r"(\d+)\s*(?:per|every)\s*(\d+)\s*months?", lambda m: int(m.group(2))),
        # "1 per calendar year", "2 per benefit year"
        (r"(\d+)\s*per\s*(?:calendar|benefit|plan)?\s*year", lambda m: 12),
        # "once every 3 years"
        (r"(?:once\s*)?(?:per|every)\s*(\d+)\s*years?", lambda m: int(m.group(1)) * 12),
        # "every 6 months"
        (r"every\s*(\d+)\s*months?", lambda m: int(m.group(1))),
        # "annual", "yearly"
        (r"\b(?:annual|yearly)\b", lambda m: 12),
    ]

    for pattern, extractor in patterns:
        match = re.search(pattern, text)
        if match:
            return extractor(match)

    return None


def parse_frequency_count(frequency_text: str) -> int:
    """
    Parse the count from a frequency limitation text.

    Examples:
    - "2 per calendar year" -> 2
    - "1 per 6 months" -> 1
    - "once every 3 years" -> 1

    Args:
        frequency_text: Frequency limitation text.

    Returns:
        Number of services allowed in the period (defaults to 1).
    """
    text = frequency_text.lower().strip()

    # "once" means 1
    if text.startswith("once"):
        return 1

    # Look for leading number
    match = re.match(r"(\d+)", text)
    if match:
        return int(match.group(1))

    return 1


def extract_cdt_codes(text: str) -> list[str]:
    """
    Extract CDT codes from text.

    CDT codes follow the pattern D#### (e.g., D0120, D1110).

    Args:
        text: Text potentially containing CDT codes.

    Returns:
        List of CDT codes found.
    """
    pattern = r"\bD\d{4}\b"
    return re.findall(pattern, text, re.IGNORECASE)


def normalize_phone(phone: str | None) -> Optional[str]:
    """
    Normalize a phone number to digits only.

    Args:
        phone: Phone number string.

    Returns:
        10-digit phone number or None.
    """
    if not phone:
        return None

    digits = re.sub(r"\D", "", phone)

    # Remove leading 1 if 11 digits
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]

    if len(digits) == 10:
        return digits

    return None


def format_phone(phone: str | None) -> str:
    """
    Format a phone number for display.

    Args:
        phone: 10-digit phone number.

    Returns:
        Formatted phone like "(555) 123-4567" or original if invalid.
    """
    normalized = normalize_phone(phone)
    if normalized and len(normalized) == 10:
        return f"({normalized[:3]}) {normalized[3:6]}-{normalized[6:]}"
    return phone or ""
