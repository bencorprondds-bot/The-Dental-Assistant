"""Tests for parsing utilities."""

import pytest
from datetime import date
from decimal import Decimal

from src.utils.parsing import (
    parse_currency,
    parse_percentage,
    parse_date,
    parse_frequency_months,
    parse_frequency_count,
    extract_cdt_codes,
)


class TestParseCurrency:
    """Tests for parse_currency function."""

    def test_parse_with_dollar_sign(self):
        assert parse_currency("$1,234.56") == Decimal("1234.56")

    def test_parse_without_dollar_sign(self):
        assert parse_currency("1234.56") == Decimal("1234.56")

    def test_parse_whole_number(self):
        assert parse_currency("$1,000") == Decimal("1000")

    def test_parse_with_currency_suffix(self):
        assert parse_currency("1,234.56 USD") == Decimal("1234.56")

    def test_parse_empty_string(self):
        assert parse_currency("") is None

    def test_parse_none(self):
        assert parse_currency(None) is None

    def test_parse_invalid(self):
        assert parse_currency("not a number") is None


class TestParsePercentage:
    """Tests for parse_percentage function."""

    def test_parse_with_percent_sign(self):
        assert parse_percentage("80%") == 80

    def test_parse_without_percent_sign(self):
        assert parse_percentage("80") == 80

    def test_parse_with_text(self):
        assert parse_percentage("80 percent") == 80

    def test_parse_decimal_form(self):
        assert parse_percentage("0.80") == 80

    def test_parse_empty_string(self):
        assert parse_percentage("") is None

    def test_parse_none(self):
        assert parse_percentage(None) is None


class TestParseDate:
    """Tests for parse_date function."""

    def test_parse_us_format(self):
        assert parse_date("01/15/2024") == date(2024, 1, 15)

    def test_parse_iso_format(self):
        assert parse_date("2024-01-15") == date(2024, 1, 15)

    def test_parse_edi_format(self):
        assert parse_date("20240115") == date(2024, 1, 15)

    def test_parse_written_format(self):
        assert parse_date("January 15, 2024") == date(2024, 1, 15)

    def test_parse_empty_string(self):
        assert parse_date("") is None

    def test_parse_none(self):
        assert parse_date(None) is None

    def test_parse_invalid(self):
        assert parse_date("not a date") is None


class TestParseFrequencyMonths:
    """Tests for parse_frequency_months function."""

    def test_per_calendar_year(self):
        assert parse_frequency_months("2 per calendar year") == 12

    def test_per_months(self):
        assert parse_frequency_months("1 per 6 months") == 6

    def test_per_sixty_months(self):
        assert parse_frequency_months("1 per 60 months") == 60

    def test_every_years(self):
        assert parse_frequency_months("once every 3 years") == 36

    def test_lifetime(self):
        assert parse_frequency_months("1 per lifetime") is None

    def test_annual(self):
        assert parse_frequency_months("annual limit") == 12


class TestParseFrequencyCount:
    """Tests for parse_frequency_count function."""

    def test_explicit_count(self):
        assert parse_frequency_count("2 per calendar year") == 2

    def test_once(self):
        assert parse_frequency_count("once every 3 years") == 1

    def test_default(self):
        assert parse_frequency_count("per calendar year") == 1


class TestExtractCdtCodes:
    """Tests for extract_cdt_codes function."""

    def test_single_code(self):
        assert extract_cdt_codes("The code D0120 applies") == ["D0120"]

    def test_multiple_codes(self):
        codes = extract_cdt_codes("Codes D0120 and D1110 are covered")
        assert "D0120" in codes
        assert "D1110" in codes

    def test_lowercase(self):
        assert extract_cdt_codes("code d0120") == ["d0120"]

    def test_no_codes(self):
        assert extract_cdt_codes("No codes here") == []
