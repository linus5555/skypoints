from datetime import date
import pytest
from skypoints.dates import parse_date


# --- ISO format (AUS, IND) ---

def test_iso_simple_date():
    assert parse_date("2022-05-11", "iso") == date(2022, 5, 11)

def test_iso_with_time_part():
    # India's dates arrive as 'YYYY-MM-DD 00:00:00'
    assert parse_date("1998-12-01 00:00:00", "iso") == date(1998, 12, 1)

def test_iso_invalid_month_returns_none():
    # Jonnathan's broken enrollment date
    assert parse_date("2021-13-13", "iso") is None


# --- US integer format (USA) ---

def test_us_seven_digit_date():
    assert parse_date("6152022", "us_mmddyyyy") == date(2022, 6, 15)

def test_us_eight_digit_date():
    assert parse_date("12282021", "us_mmddyyyy") == date(2021, 12, 28)

def test_us_excel_float_text():
    assert parse_date("6152022.0", "us_mmddyyyy") == date(2022, 6, 15)

def test_us_invalid_returns_none():
    assert parse_date("99999999", "us_mmddyyyy") is None


# --- missing values (all formats) ---

@pytest.mark.parametrize("value", [None, "", "NULL", "null", "nan", float("nan")])
def test_missing_values_return_none(value):
    assert parse_date(value, "iso") is None


# --- programmer error ---

def test_unknown_format_raises():
    with pytest.raises(ValueError):
        parse_date("2022-01-01", "bogus")