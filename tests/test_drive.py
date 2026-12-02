from datetime import date
from skypoints.derive import compute_age, is_stale


# --- age ---

def test_age_basic():
    assert compute_age(date(2000, 1, 1), date(2022, 1, 1)) == 22

def test_age_day_before_birthday():
    assert compute_age(date(2000, 6, 15), date(2022, 6, 14)) == 21

def test_age_on_birthday():
    assert compute_age(date(2000, 6, 15), date(2022, 6, 15)) == 22

def test_age_missing_dob():
    assert compute_age(None, date(2022, 1, 1)) is None


# --- staleness ---

def test_stale_true_when_long_ago():
    assert is_stale(date(2022, 1, 1), date(2022, 5, 1)) is True   # 120 days

def test_stale_false_when_recent():
    assert is_stale(date(2022, 1, 1), date(2022, 3, 1)) is False  # 59 days

def test_stale_exactly_90_days_is_not_stale():
    assert is_stale(date(2022, 1, 1), date(2022, 4, 1)) is False  # exactly 90 days

def test_stale_91_days_is_stale():
    assert is_stale(date(2022, 1, 1), date(2022, 4, 2)) is True   # 91 days

def test_stale_missing_flight_date():
    assert is_stale(None, date(2022, 1, 1)) is None