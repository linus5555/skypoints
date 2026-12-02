"""Derived member attributes for the SkyPoints pipeline."""

from datetime import date


def compute_age(dob, as_of):
    """Whole years from dob to as_of. None if dob is missing."""
    if dob is None:
        return None
    years = as_of.year - dob.year
    # if the birthday hasn't happened yet this year, subtract one
    if (as_of.month, as_of.day) < (dob.month, dob.day):
        years -= 1
    return years


def is_stale(flight_date, as_of, threshold_days=90):
    """True if more than threshold_days have passed since flight_date.
    None if flight_date is missing."""
    if flight_date is None:
        return None
    return (as_of - flight_date).days > threshold_days